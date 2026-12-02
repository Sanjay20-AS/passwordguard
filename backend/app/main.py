from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.analyze import router as analyze_router
from app.api.history import router as history_router
from app.core.config import APP_NAME, CORS_ORIGINS
from app.database.db import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title=APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)


MAX_ANALYZE_BODY_BYTES = 16 * 1024  # 16 KiB


class _PayloadTooLargeError(Exception):
    pass


class LimitAnalyzeBodyMiddleware:
    """ASGI middleware enforcing a 16 KiB incremental body-size limit on POST /api/v1/analyze."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if (
            scope.get("type") == "http"
            and scope.get("method") == "POST"
            and scope.get("path") == "/api/v1/analyze"
        ):
            headers = dict(scope.get("headers", []))
            raw_len = headers.get(b"content-length")
            if raw_len is not None:
                try:
                    if int(raw_len.decode("ascii")) > MAX_ANALYZE_BODY_BYTES:
                        await self._send_413(scope, receive, send)
                        return
                except (ValueError, UnicodeDecodeError):
                    pass

            received_bytes = 0

            async def limited_receive():
                nonlocal received_bytes
                message = await receive()
                if message.get("type") == "http.request":
                    received_bytes += len(message.get("body", b""))
                    if received_bytes > MAX_ANALYZE_BODY_BYTES:
                        raise _PayloadTooLargeError()
                return message

            try:
                await self.app(scope, limited_receive, send)
            except _PayloadTooLargeError:
                await self._send_413(scope, receive, send)
            return

        await self.app(scope, receive, send)

    @staticmethod
    async def _send_413(scope, receive, send) -> None:
        response = JSONResponse(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            content={"detail": "Request payload too large."},
        )
        await response(scope, receive, send)


app.add_middleware(LimitAnalyzeBodyMiddleware)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return sanitized validation errors without echoing submitted input values."""
    sanitized_errors = [
        {
            "loc": err.get("loc", []),
            "msg": err.get("msg", "Invalid input"),
            "type": err.get("type", "value_error"),
        }
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": sanitized_errors},
    )


app.include_router(analyze_router)
app.include_router(history_router)


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    """Return minimal application health status."""
    return {
        "application": APP_NAME,
        "status": "healthy",
    }
