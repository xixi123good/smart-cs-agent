"""异常体系"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import traceback

class BizException(Exception):
    def __init__(self, code: int, message: str, status_code: int = 400):
        self.code, self.message, self.status_code = code, message, status_code
        super().__init__(message)

class NotFoundException(BizException):
    def __init__(self, msg="资源不存在"): super().__init__(40400, msg, 404)

class RateLimitException(BizException):
    def __init__(self, msg="请求过于频繁"): super().__init__(42900, msg, 429)

def success_response(data=None, message="success"):
    return {"code": 0, "message": message, "data": data}

def error_response(code, message, data=None):
    return {"code": code, "message": message, "data": data}

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(BizException)
    async def biz_handler(request: Request, exc: BizException):
        return JSONResponse(status_code=exc.status_code, content=error_response(exc.code, exc.message))

    @app.exception_handler(RequestValidationError)
    async def val_handler(request: Request, exc: RequestValidationError):
        errors = [f"{'.'.join(str(l) for l in e['loc'])}: {e['msg']}" for e in exc.errors()]
        return JSONResponse(status_code=422, content=error_response(42200, "参数校验失败", errors))

    @app.exception_handler(Exception)
    async def global_handler(request: Request, exc: Exception):
        traceback.print_exc()
        return JSONResponse(status_code=500, content=error_response(50000, "服务器内部错误"))