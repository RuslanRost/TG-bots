from __future__ import annotations

import asyncio
import html
import logging
from datetime import date
from urllib.parse import urlencode

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import BotCommand, CallbackQuery, InlineKeyboardMarkup, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from tourism_bots.config import load_settings

logger = logging.getLogger(__name__)

PRACTICES: dict[str, dict[str, object]] = {
    "breath": {
        "title": "Дыхательные упражнения",
        "emoji": "🌬️",
        "steps": {
            1: [
                "Сядь удобно и выпрями спину. Вдох носом на 4 счета, мягкий выдох на 4. 🌿",
                "Положи ладонь на живот и сделай еще 4 спокойных цикла. Почувствуй, как дыхание замедляется.",
                "Визуальная пауза: представь, что вдыхаешь свет, а на выдохе отпускаешь шум. ✨",
            ],
            2: [
                "Сядь удобно и выпрями спину. Вдох носом на 4 счета, мягкий выдох на 4. 🌿",
                "Сделай 6 спокойных циклов и следи, чтобы плечи оставались расслабленными.",
                "Добавь ритм 4-4-6: вдох, короткая пауза, длинный выдох. Это быстро снижает внутреннюю суету.",
                "Мини-вставка: 🌬️🌬️🌬️ С каждым выдохом лицо и шея становятся мягче.",
            ],
            3: [
                "Сядь удобно и выпрями спину. Вдох носом на 4 счета, мягкий выдох на 4. 🌿",
                "Сделай 6 спокойных циклов и следи, чтобы плечи оставались расслабленными.",
                "Перейди на ритм 4-4-6: вдох, пауза, длинный выдох. Не форсируй глубину.",
                "Положи одну ладонь на грудь, вторую на живот и почувствуй, как дыхание становится ниже и тише.",
                "Визуализация: на выдохе мысленно освобождай место для спокойствия. 🌙",
            ],
        },
        "closings": [
            "Поздравляю! Ты — Zen Master! 🌿",
            "Твоя энергия +10 к спокойствию 🌿🧘‍♂️",
        ],
        "bonus": "Сделай 1 минуту дыхания каждый день и открывай новые туры для мягкого релакса.",
    },
    "stretch": {
        "title": "Легкая йога / растяжка",
        "emoji": "🧘",
        "steps": {
            1: [
                "Встань или сядь устойчиво. Потянись макушкой вверх, плечи опусти вниз. 🧘",
                "Сделай мягкий наклон головы вправо и влево, задерживаясь по 2 дыхания на каждую сторону.",
                "Подними руки вверх, потянись и на выдохе плавно опусти. Мини-вставка: 🌞",
            ],
            2: [
                "Встань или сядь устойчиво. Потянись макушкой вверх, плечи опусти вниз. 🧘",
                "Сделай мягкий наклон головы вправо и влево, задерживаясь по 2 дыхания на каждую сторону.",
                "Добавь раскрытие грудного отдела: сцепи ладони за спиной или просто отведи плечи назад.",
                "Наклонись вперед настолько, насколько приятно телу. Без рывков, только мягкое удлинение. 🌿",
            ],
            3: [
                "Встань или сядь устойчиво. Потянись макушкой вверх, плечи опусти вниз. 🧘",
                "Сделай мягкий наклон головы вправо и влево, задерживаясь по 2 дыхания на каждую сторону.",
                "Добавь раскрытие грудного отдела: сцепи ладони за спиной или просто отведи плечи назад.",
                "Перейди в мягкий наклон вперед и сделай 4 спокойных вдоха-выдоха.",
                "Заверши позой силы: руки вверх, длинная спина, спокойный взгляд перед собой. ✨",
            ],
        },
        "closings": [
            "Тело сказало спасибо. А Йога-Мастер это заметил. 😌",
            "Гибкость +5, суета -7. Неплохой обмен. 🌿",
        ],
        "bonus": "Даже 2 минуты мягкой растяжки в день меняют ощущение тела заметнее, чем кажется.",
    },
    "meditation": {
        "title": "Медитация с визуализацией",
        "emoji": "🪷",
        "steps": {
            1: [
                "Закрой глаза или смягчи взгляд. Представь тихое место, где тебе спокойно. 🪷",
                "С каждым вдохом делай картинку ярче: воздух, свет, цвет неба или воды.",
                "На выдохе отпусти лишние мысли и оставь только ощущение опоры. 🌊",
            ],
            2: [
                "Закрой глаза или смягчи взгляд. Представь тихое место, где тебе спокойно. 🪷",
                "Добавь детали: звук ветра, тепло солнца, запах леса или моря.",
                "Представь, что ты идешь по этой локации медленно и без спешки.",
                "На выдохе отпусти лишние мысли и зафиксируй внутри одну спокойную картинку. ✨",
            ],
            3: [
                "Закрой глаза или смягчи взгляд. Представь тихое место, где тебе спокойно. 🪷",
                "Добавь детали: звук ветра, тепло солнца, запах леса или моря.",
                "Представь, что ты идешь по этой локации медленно и без спешки.",
                "Найди в этой картине точку силы: лавку у воды, солнечную поляну или камень на тропе.",
                "Сделай 3 спокойных выдоха и забери это ощущение с собой в день. 🌙",
            ],
        },
        "closings": [
            "Ментальный Wi‑Fi восстановлен. Соединение со спокойствием стабильное. 📶",
            "Ты официально прокачал навык внутренней тишины. 🪷",
        ],
        "bonus": "Сессия дня работает лучше всего, если делать ее в одно и то же время хотя бы 3 дня подряд.",
    },
}


def main() -> None:
    asyncio.run(run_yoga_bot())


async def run_yoga_bot() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    settings = load_settings("https://example.com/wellness-tours")

    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = Dispatcher()
    dispatcher.include_router(build_router(settings.platform_url))

    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Начать мини-сессию"),
            BotCommand(command="daily", description="Сессия дня"),
            BotCommand(command="help", description="Как работает бот"),
        ]
    )

    logger.info("Starting YogaBot")
    await dispatcher.start_polling(bot)


def build_router(platform_url: str) -> Router:
    router = Router(name="yoga")

    @router.message(CommandStart())
    async def handle_start(message: Message) -> None:
        await message.answer(_welcome_text(), reply_markup=duration_keyboard())

    @router.message(Command("help"))
    async def handle_help(message: Message) -> None:
        await message.answer(
            "Я Йога-Мастер. Выберите длительность 1-3 минуты, затем тип практики и по желанию мини-челлендж. "
            "После сессии дам кнопку с турами для вашего типа релакса.",
            reply_markup=duration_keyboard(),
        )

    @router.message(Command("daily"))
    async def handle_daily(message: Message) -> None:
        practice_code, duration = _daily_recommendation()
        practice = PRACTICES[practice_code]
        await message.answer(
            f"<b>Сессия дня</b>\n{practice['emoji']} {html.escape(str(practice['title']))}\n"
            f"Длительность: {duration} мин.\nПопробуй пройти ее сегодня без отвлечений.",
            reply_markup=challenge_keyboard(practice_code, duration),
        )

    @router.callback_query(F.data.startswith("yoga:duration:"))
    async def handle_duration(callback: CallbackQuery) -> None:
        _, _, _, raw_duration = callback.data.split(":", maxsplit=3)
        duration = int(raw_duration)
        if callback.message:
            await callback.message.answer(
                f"<b>Отлично.</b> Выбрано: {duration} минута(ы).\nТеперь выберите формат практики.",
                reply_markup=practice_keyboard(duration),
            )
        await callback.answer()

    @router.callback_query(F.data.startswith("yoga:practice:"))
    async def handle_practice(callback: CallbackQuery) -> None:
        _, _, practice_code, raw_duration = callback.data.split(":", maxsplit=3)
        practice = PRACTICES[practice_code]
        duration = int(raw_duration)
        if callback.message:
            await callback.message.answer(
                f"{practice['emoji']} <b>{html.escape(str(practice['title']))}</b>\n"
                f"Сессия на {duration} минута(ы).\nДобавить мини-челлендж?",
                reply_markup=challenge_keyboard(practice_code, duration),
            )
        await callback.answer()

    @router.callback_query(F.data.startswith("yoga:challenge:"))
    async def handle_challenge(callback: CallbackQuery) -> None:
        _, _, practice_code, raw_duration, challenge_flag = callback.data.split(":", maxsplit=4)
        duration = int(raw_duration)
        challenge = challenge_flag == "yes"
        if callback.message:
            await callback.message.answer(
                _render_session(practice_code, duration, challenge),
                reply_markup=session_result_keyboard(platform_url, practice_code, duration, challenge),
            )
        await callback.answer("Сессия готова")

    @router.callback_query(F.data == "yoga:restart")
    async def handle_restart(callback: CallbackQuery) -> None:
        if callback.message:
            await callback.message.answer(_welcome_text(), reply_markup=duration_keyboard())
        await callback.answer()

    @router.message()
    async def handle_other(message: Message) -> None:
        await message.answer(
            "Напишите /start, чтобы выбрать мини-сессию, или /daily, чтобы получить сессию дня.",
            reply_markup=duration_keyboard(),
        )

    return router


def duration_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="1 минута", callback_data="yoga:duration:1")
    builder.button(text="2 минуты", callback_data="yoga:duration:2")
    builder.button(text="3 минуты", callback_data="yoga:duration:3")
    builder.button(text="Сессия дня", callback_data=f"yoga:practice:{_daily_recommendation()[0]}:{_daily_recommendation()[1]}")
    builder.adjust(3, 1)
    return builder.as_markup()


def practice_keyboard(duration: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🌬️ Дыхание", callback_data=f"yoga:practice:breath:{duration}")
    builder.button(text="🧘 Йога / растяжка", callback_data=f"yoga:practice:stretch:{duration}")
    builder.button(text="🪷 Медитация", callback_data=f"yoga:practice:meditation:{duration}")
    builder.adjust(1)
    return builder.as_markup()


def challenge_keyboard(practice_code: str, duration: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Да, хочу челлендж", callback_data=f"yoga:challenge:{practice_code}:{duration}:yes")
    builder.button(text="Без челленджа", callback_data=f"yoga:challenge:{practice_code}:{duration}:no")
    builder.adjust(1)
    return builder.as_markup()


def session_result_keyboard(platform_url: str, practice_code: str, duration: int, challenge: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Еще одна сессия", callback_data="yoga:restart")
    builder.button(
        text="Смотреть туры для вашего типа релакса",
        url=_platform_url(platform_url, practice_code, duration, challenge),
    )
    builder.adjust(1)
    return builder.as_markup()


def _welcome_text() -> str:
    return (
        "<b>Привет! Я Йога-Мастер.</b>\n"
        "Помогу быстро перезагрузиться за 1, 2 или 3 минуты.\n\n"
        "Доступно:\n"
        "🌬️ дыхательные упражнения\n"
        "🧘 легкая йога / растяжка\n"
        "🪷 медитация с визуализацией\n\n"
        "Можно добавить мини-челлендж и пройти сессию вместе со мной."
    )


def _render_session(practice_code: str, duration: int, challenge: bool) -> str:
    practice = PRACTICES[practice_code]
    steps = practice["steps"][duration]
    closing = practice["closings"][duration % len(practice["closings"])]
    lines = [
        f"{practice['emoji']} <b>{html.escape(str(practice['title']))}</b>",
        f"<b>Длительность:</b> {duration} мин.",
        f"<b>Формат:</b> {'мини-челлендж включен' if challenge else 'свободная практика'}",
        "",
    ]

    if challenge:
        lines.extend(
            [
                "🔥 <b>Мини-челлендж:</b> попробуй пройти всю сессию без переключения на уведомления.",
                "",
            ]
        )

    for index, step in enumerate(steps, start=1):
        lines.append(f"<b>Шаг {index}.</b> {html.escape(step)}")

    lines.extend(
        [
            "",
            f"<b>Финиш:</b> {html.escape(str(closing))}",
            f"<i>{html.escape(str(practice['bonus']))}</i>",
        ]
    )
    return "\n".join(lines)


def _platform_url(platform_url: str, practice_code: str, duration: int, challenge: bool) -> str:
    params = urlencode(
        {
            "practice": practice_code,
            "duration": duration,
            "engagement": "challenge" if challenge else "basic",
            "source": "yoga_bot",
        }
    )
    separator = "&" if "?" in platform_url else "?"
    return f"{platform_url}{separator}{params}"


def _daily_recommendation() -> tuple[str, int]:
    practice_codes = list(PRACTICES.keys())
    daily_index = date.today().toordinal()
    return practice_codes[daily_index % len(practice_codes)], daily_index % 3 + 1


if __name__ == "__main__":
    main()
