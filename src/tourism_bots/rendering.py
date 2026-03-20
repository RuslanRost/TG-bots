from __future__ import annotations

import html

from tourism_bots.models import AnalysisResult, BotProfile, SampleOption


def render_analysis(profile: BotProfile, result: AnalysisResult, source_label: str) -> str:
    lines = [
        f"<b>{html.escape(result.headline)}</b>",
        "",
        f"<b>Категория:</b> {html.escape(result.category)}",
        f"<b>Профиль интереса:</b> {html.escape(result.interest)}",
        f"<b>Уверенность:</b> {result.confidence}%",
        "",
        f"<b>Кратко:</b> {html.escape(result.summary)}",
        f"<b>Факт:</b> {html.escape(result.fact)}",
        f"<b>Совет:</b> {html.escape(result.advice)}",
        "",
        "<b>Мини-инфографика</b>",
    ]

    for label, score in result.segments.items():
        lines.append(f"{html.escape(label)}: {_bar(score)} {score}%")

    lines.extend(
        [
            "",
            f"<i>Источник: {html.escape(source_label)}. Бот не хранит персональные данные и не делает чувствительных выводов.</i>",
        ]
    )
    return "\n".join(lines)


def render_samples(profile: BotProfile) -> str:
    lines = [f"<b>{html.escape(profile.samples_intro)}</b>"]
    for sample in profile.samples:
        lines.append(f"{sample.emoji} <b>{html.escape(sample.title)}</b> - {html.escape(sample.hint)}")
    return "\n".join(lines)


def render_proxy_missing(profile: BotProfile) -> str:
    return (
        "Анализ пользовательских фото сейчас недоступен, потому что не настроен ProxyAPI. "
        "Бот остается рабочим: выберите один из встроенных примеров ниже или заполните "
        "<code>PROXYAPI_BASE_URL</code>, <code>PROXYAPI_KEY</code>, <code>PROXYAPI_MODEL</code>."
    )


def sample_source_label(sample: SampleOption) -> str:
    return f"встроенный пример: {sample.title}"


def _bar(score: int) -> str:
    filled = max(1, min(10, round(score / 10)))
    return "█" * filled + "░" * (10 - filled)
