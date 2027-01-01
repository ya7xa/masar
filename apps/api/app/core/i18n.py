from typing import Literal

from fastapi import Request

Locale = Literal["ar", "en"]
LOCALES: tuple[Locale, ...] = ("ar", "en")
DEFAULT_LOCALE: Locale = "ar"


def resolve_locale(request: Request) -> Locale:
    """?locale= wins, then Accept-Language, then Arabic."""
    q = request.query_params.get("locale")
    if q in LOCALES:
        return q  # type: ignore[return-value]
    header = request.headers.get("accept-language", "")
    for part in header.split(","):
        tag = part.split(";")[0].strip().lower()[:2]
        if tag in LOCALES:
            return tag  # type: ignore[return-value]
    return DEFAULT_LOCALE


def get_locale(request: Request) -> Locale:
    return resolve_locale(request)
