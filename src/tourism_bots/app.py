from __future__ import annotations

import asyncio
import logging
from io import BytesIO

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatAction, ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import BotCommand, CallbackQuery, InlineKeyboardMarkup, Message
from aiogram.utils.chat_action import ChatActionSender
from aiogram.utils.keyboard import InlineKeyboardBuilder

from tourism_bots.config import load_settings
from tourism_bots.models import BotProfile
from tourism_bots.profiles import PROFILES
from tourism_bots.proxy_api import ProxyApiClient
from tourism_bots.rendering import render_analysis, render_proxy_missing, render_samples, sample_source_label

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)


def main_for_profile(profile_slug: str) -> None:
    profile = PROFILES[profile_slug]
    asyncio.run(run_bot(profile))


async def run_bot(profile: BotProfile) -> None:
    settings = load_settings(profile.default_platform_url)
    proxy_client = ProxyApiClient(settings)

    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = Dispatcher()
    dispatcher.include_router(build_router(profile, proxy_client, settings.platform_url))

    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Перезапустить сценарий"),
            BotCommand(command="samples", description="Показать встроенные примеры"),
            BotCommand(command="help", description="Краткая инструкция"),
        ]
    )

    logger.info("Starting %s", profile.display_name)
    await dispatcher.start_polling(bot)


def build_router(profile: BotProfile, proxy_client: ProxyApiClient, platform_url: str) -> Router:
    router = Router(name=profile.slug)
    sample_map = {sample.code: sample for sample in profile.samples}

    @router.message(CommandStart())
    async def handle_start(message: Message) -> None:
        await message.answer(profile.greeting, reply_markup=start_keyboard(profile, platform_url))
        await message.answer(render_samples(profile), reply_markup=samples_keyboard(profile, platform_url))

    @router.message(Command("help"))
    async def handle_help(message: Message) -> None:
        await message.answer(
            "Пришлите фото по теме бота или выберите встроенный пример. "
            "Бот не хранит личные данные, не использует распознавание лиц и выдает только продуктовую сегментацию.",
            reply_markup=start_keyboard(profile, platform_url),
        )

    @router.message(Command("samples"))
    async def handle_samples(message: Message) -> None:
        await message.answer(render_samples(profile), reply_markup=samples_keyboard(profile, platform_url))

    @router.callback_query(F.data == "samples")
    async def handle_samples_callback(callback: CallbackQuery) -> None:
        if callback.message:
            await callback.message.answer(render_samples(profile), reply_markup=samples_keyboard(profile, platform_url))
        await callback.answer()

    @router.callback_query(F.data.startswith("sample:"))
    async def handle_sample_callback(callback: CallbackQuery) -> None:
        _, sample_code = callback.data.split(":", maxsplit=1)
        sample = sample_map.get(sample_code)
        if not sample:
            await callback.answer("Пример не найден", show_alert=True)
            return
        if callback.message:
            await callback.message.answer(
                render_analysis(profile, sample.result, sample_source_label(sample)),
                reply_markup=result_keyboard(profile, platform_url),
            )
        await callback.answer()

    @router.message(F.photo)
    async def handle_photo(message: Message, bot: Bot) -> None:
        await _handle_image_message(message, bot, profile, proxy_client, platform_url)

    @router.message(F.document)
    async def handle_document_image(message: Message, bot: Bot) -> None:
        if not message.document or not message.document.mime_type or not message.document.mime_type.startswith("image/"):
            await message.answer(
                "Документ получен, но это не изображение. Отправьте фото или картинку файлом.",
                reply_markup=start_keyboard(profile, platform_url),
            )
            return
        await _handle_image_message(message, bot, profile, proxy_client, platform_url)

    @router.message()
    async def handle_other(message: Message) -> None:
        await message.answer(
            "Нужна фотография по тематике бота или выбор одного из примеров.",
            reply_markup=start_keyboard(profile, platform_url),
        )

    return router


async def _handle_image_message(
    message: Message,
    bot: Bot,
    profile: BotProfile,
    proxy_client: ProxyApiClient,
    platform_url: str,
) -> None:
    if not proxy_client.enabled:
        await message.answer(render_proxy_missing(profile), reply_markup=samples_keyboard(profile, platform_url))
        return

    image_bytes, mime_type = await _download_image_bytes(message, bot)
    if not image_bytes:
        await message.answer("Не удалось получить изображение. Попробуйте отправить фото еще раз.")
        return

    async with ChatActionSender(action=ChatAction.TYPING, bot=bot, chat_id=message.chat.id):
        result = await proxy_client.analyze_image(profile, image_bytes, mime_type)

    if not result:
        await message.answer(
            "Прокси API не вернул корректный разбор изображения. "
            "Попробуйте другое фото или используйте встроенный пример.",
            reply_markup=samples_keyboard(profile, platform_url),
        )
        return

    await message.answer(
        render_analysis(profile, result, "анализ пользовательского фото"),
        reply_markup=result_keyboard(profile, platform_url),
    )


async def _download_image_bytes(message: Message, bot: Bot) -> tuple[bytes, str]:
    buffer = BytesIO()

    if message.photo:
        telegram_file = await bot.get_file(message.photo[-1].file_id)
        await bot.download_file(telegram_file.file_path, destination=buffer)
        return buffer.getvalue(), "image/jpeg"

    if message.document and message.document.mime_type and message.document.mime_type.startswith("image/"):
        telegram_file = await bot.get_file(message.document.file_id)
        await bot.download_file(telegram_file.file_path, destination=buffer)
        return buffer.getvalue(), message.document.mime_type

    return b"", "image/jpeg"


def start_keyboard(profile: BotProfile, platform_url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Показать примеры", callback_data="samples")
    builder.button(text=profile.platform_button_text, url=platform_url)
    builder.adjust(1)
    return builder.as_markup()


def samples_keyboard(profile: BotProfile, platform_url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for sample in profile.samples:
        builder.button(text=f"{sample.emoji} {sample.title}", callback_data=f"sample:{sample.code}")
    builder.button(text=profile.platform_button_text, url=platform_url)
    builder.adjust(1)
    return builder.as_markup()


def result_keyboard(profile: BotProfile, platform_url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Выбрать другой пример", callback_data="samples")
    builder.button(text=profile.platform_button_text, url=platform_url)
    builder.adjust(1)
    return builder.as_markup()
