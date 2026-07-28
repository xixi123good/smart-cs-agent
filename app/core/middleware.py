"""请求追踪中间件"""
import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging import request_id_var, generate_request_id, get_logger

logger = get_logger("middleware")

class RequestTracingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        req_id = request.headers.get("X-Request-ID", generate_request_id())
        request_id_var.set(req_id)
        start = time.time()
        await logger.ainfo("request_started", method=request.method, path=request.url.path)
        response: Response = await call_next(request)
        await logger.ainfo("request_completed", status=response.status_code, latency_ms=int((time.time()-start)*1000))
        response.headers["X-Request-ID"] = req_id
        return response