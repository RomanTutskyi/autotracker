
import hashlib
import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.services.logger import access_logger


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()

        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )

        method = request.method
        path = request.url.path

        api_key = request.headers.get("X-API-Key")

        if api_key:
            key_id = hashlib.sha256(
                api_key.encode("utf-8")
            ).hexdigest()[:16]
        else:
            key_id = "anonymous"

        try:
            response = await call_next(request)

        except Exception:
            duration = (
                time.perf_counter() - start_time
            ) * 1000

            access_logger.error(
                "%s | key_id=%s | %s | %s | %s | %.2f ms",
                client_ip,
                key_id,
                method,
                path,
                500,
                duration,
            )

            raise

        duration = (
            time.perf_counter() - start_time
        ) * 1000

        access_logger.info(
            "%s | key_id=%s | %s | %s | %s | %.2f ms",
            client_ip,
            key_id,
            method,
            path,
            response.status_code,
            duration,
        )

        response.headers["X-Process-Time"] = (
            f"{duration:.2f}"
        )

        return response
