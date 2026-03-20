from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AnalysisResult:
    headline: str
    category: str
    interest: str
    summary: str
    advice: str
    fact: str
    confidence: int
    segments: dict[str, int]
    source: str = "ai"

    @classmethod
    def from_payload(
        cls,
        payload: dict[str, object],
        allowed_categories: list[str],
        allowed_interests: list[str],
    ) -> "AnalysisResult":
        category = _pick_allowed(str(payload.get("category", "")), allowed_categories)
        interest = _pick_allowed(str(payload.get("interest", "")), allowed_interests)
        headline = _clean_text(payload.get("headline")) or f"{category}: вероятный интерес {interest}"
        summary = _clean_text(payload.get("summary")) or "Видна сцена, связанная с туристическим интересом."
        advice = _clean_text(payload.get("advice")) or "Подберите тур под уровень интереса и сезон."
        fact = _clean_text(payload.get("fact")) or "Маршрут лучше подбирать по формату впечатления, а не только по локации."
        confidence = _clamp_int(payload.get("confidence"), 74)
        raw_segments = payload.get("segments")
        segments = _normalize_segments(raw_segments, allowed_interests, interest)

        return cls(
            headline=headline,
            category=category,
            interest=interest,
            summary=summary,
            advice=advice,
            fact=fact,
            confidence=confidence,
            segments=segments,
        )


@dataclass(frozen=True)
class SampleOption:
    code: str
    emoji: str
    title: str
    hint: str
    result: AnalysisResult


@dataclass(frozen=True)
class BotProfile:
    slug: str
    display_name: str
    greeting: str
    samples_intro: str
    categories: list[str]
    interests: list[str]
    platform_button_text: str
    default_platform_url: str
    samples: list[SampleOption]


def _clean_text(value: object) -> str:
    return str(value).strip() if value is not None else ""


def _pick_allowed(value: str, allowed: list[str]) -> str:
    normalized = value.strip().lower()
    by_lower = {item.lower(): item for item in allowed}
    return by_lower.get(normalized, allowed[0])


def _clamp_int(value: object, default: int) -> int:
    try:
        parsed = int(float(str(value)))
    except (TypeError, ValueError):
        return default
    return max(0, min(100, parsed))


def _normalize_segments(raw: object, allowed: list[str], primary: str) -> dict[str, int]:
    if isinstance(raw, dict):
        normalized: dict[str, int] = {}
        lower_allowed = {item.lower(): item for item in allowed}
        for key, value in raw.items():
            safe_key = lower_allowed.get(str(key).strip().lower())
            if safe_key:
                normalized[safe_key] = _clamp_int(value, 0)
        if normalized:
            return _fill_missing_segments(normalized, allowed, primary)
    return _default_segments(allowed, primary)


def _fill_missing_segments(
    segments: dict[str, int],
    allowed: list[str],
    primary: str,
) -> dict[str, int]:
    output = dict(segments)
    for index, interest in enumerate(allowed):
        output.setdefault(interest, max(25, 60 - index * 12))
    output[primary] = max(output.get(primary, 0), 82)
    return output


def _default_segments(allowed: list[str], primary: str) -> dict[str, int]:
    output: dict[str, int] = {}
    for index, interest in enumerate(allowed):
        output[interest] = max(22, 68 - index * 16)
    output[primary] = 84
    return output
