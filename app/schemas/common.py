from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """统一 API 响应模型。

    Attributes:
        code: 业务状态码（通常与 HTTP 状态码一致）。
        message: 人类可读的消息。
        data: 响应数据，可为任意类型或 None。
    """

    code: int = 200
    message: str = "Success"
    data: Optional[T] = None
