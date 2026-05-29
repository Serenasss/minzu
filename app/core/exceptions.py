from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.status import HTTP_422_UNPROCESSABLE_ENTITY, HTTP_500_INTERNAL_SERVER_ERROR


async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器，统一 API 响应格式。"""

    # 处理 HTTPException（如 401、404、403 等）
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.status_code,
                "message": exc.detail,
                "data": None,
            },
        )

    # 处理 Pydantic ValidationError（请求参数校验失败）
    if isinstance(exc, ValidationError):
        return JSONResponse(
            status_code=HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "code": HTTP_422_UNPROCESSABLE_ENTITY,
                "message": "Validation Error",
                "data": exc.errors(),
            },
        )

    # 处理其他未预料的异常
    return JSONResponse(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": HTTP_500_INTERNAL_SERVER_ERROR,
            "message": "Internal Server Error",
            "data": None,
        },
    )