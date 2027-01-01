"""RFC 9457 problem details with a stable `code` and a message in the caller's language."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.i18n import resolve_locale

MESSAGES: dict[str, dict[str, str]] = {
    "not_found": {"en": "We could not find that.", "ar": "لم نعثر على ما تبحث عنه."},
    "validation_error": {
        "en": "Some of the information is not valid.",
        "ar": "بعض البيانات المدخلة غير صحيحة.",
    },
    "unauthenticated": {"en": "Please sign in first.", "ar": "يرجى تسجيل الدخول أولاً."},
    "forbidden": {
        "en": "You do not have permission to do this.",
        "ar": "ليست لديك صلاحية للقيام بذلك.",
    },
    "rate_limited": {
        "en": "Too many requests. Please wait a minute and try again.",
        "ar": "طلبات كثيرة. يرجى الانتظار دقيقة ثم المحاولة مجدداً.",
    },
    "payload_too_large": {"en": "The request is too large.", "ar": "حجم الطلب كبير جداً."},
    "conflict": {
        "en": "This conflicts with the current state.",
        "ar": "يتعارض هذا مع الحالة الحالية.",
    },
    "reviewer_must_differ": {
        "en": "The reviewer must be a different person from the author.",
        "ar": "يجب أن يكون المراجع شخصاً غير الكاتب.",
    },
    "translation_incomplete": {
        "en": "Both Arabic and English text must be complete before publishing.",
        "ar": "يجب إكمال النص العربي والإنجليزي قبل النشر.",
    },
    "source_required": {
        "en": "Add at least one official source before publishing.",
        "ar": "أضف مصدراً رسمياً واحداً على الأقل قبل النشر.",
    },
    "idempotency_mismatch": {
        "en": "This idempotency key was already used for a different request.",
        "ar": "استُخدم مفتاح التكرار هذا لطلب مختلف.",
    },
    "internal_error": {
        "en": "Something went wrong on our side.",
        "ar": "حدث خطأ من جانبنا.",
    },
}

STATUS_CODES = {
    400: "validation_error",
    401: "unauthenticated",
    403: "forbidden",
    404: "not_found",
    409: "conflict",
    413: "payload_too_large",
    422: "validation_error",
    429: "rate_limited",
}


class AppError(Exception):
    def __init__(self, status: int, code: str, extra: dict[str, Any] | None = None) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
        self.extra = extra or {}


def problem(request: Request, status: int, code: str, **extra: Any) -> JSONResponse:
    locale = resolve_locale(request)
    msg = MESSAGES.get(code, MESSAGES["internal_error"])[locale]
    body = {
        "type": f"https://masar.example/problems/{code}",
        "title": msg,
        "status": status,
        "code": code,
        "instance": request.url.path,
        **extra,
    }
    return JSONResponse(body, status_code=status, media_type="application/problem+json")


def install(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError) -> JSONResponse:
        return problem(request, exc.status, exc.code, **exc.extra)

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = STATUS_CODES.get(exc.status_code, "internal_error")
        return problem(request, exc.status_code, code)

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [
            {"loc": list(e.get("loc", [])), "type": e.get("type"), "msg": e.get("msg")}
            for e in exc.errors()
        ]
        return problem(request, 422, "validation_error", errors=errors)
