from datetime import datetime
from math import ceil
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.user import UserResponse

# 合法的分类和成色枚举值
VALID_CATEGORIES = {"计算机", "文学", "教辅", "外语", "考试", "经济", "管理", "社科", "自然科学", "艺术", "生活", "其他"}
VALID_CONDITIONS = {"全新", "几乎全新", "良好", "一般", "较差"}


class BookCreate(BaseModel):
    """发布书籍请求模型。"""
    title: str = Field(..., min_length=1, max_length=200, description="书名")
    author: str = Field(..., min_length=1, max_length=100, description="作者")
    isbn: Optional[str] = Field(None, pattern=r"^\d{13}$", description="13 位 ISBN 号")
    category: str = Field(..., description="分类")
    original_price: float = Field(..., gt=0, description="原价")
    price: float = Field(..., gt=0, description="售价")
    condition: str = Field(..., description="成色")
    description: Optional[str] = Field(None, description="描述")

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        if v not in VALID_CATEGORIES:
            raise ValueError(f"分类不合法，可选值：{', '.join(sorted(VALID_CATEGORIES))}")
        return v

    @field_validator("condition")
    @classmethod
    def validate_condition(cls, v: str) -> str:
        if v not in VALID_CONDITIONS:
            raise ValueError(f"成色不合法，可选值：{', '.join(sorted(VALID_CONDITIONS))}")
        return v

    @model_validator(mode="after")
    def check_price_le_original(self) -> "BookCreate":
        if self.original_price is not None and self.price is not None:
            if self.price > self.original_price:
                raise ValueError("售价不能高于原价")
        return self


class BookUpdate(BaseModel):
    """编辑书籍请求模型（所有字段可选）。"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    isbn: Optional[str] = Field(None, pattern=r"^\d{13}$")
    category: Optional[str] = Field(None)
    original_price: Optional[float] = Field(None, gt=0)
    price: Optional[float] = Field(None, gt=0)
    condition: Optional[str] = Field(None)
    description: Optional[str] = Field(None)

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_CATEGORIES:
            raise ValueError(f"分类不合法，可选值：{', '.join(sorted(VALID_CATEGORIES))}")
        return v

    @field_validator("condition")
    @classmethod
    def validate_condition(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_CONDITIONS:
            raise ValueError(f"成色不合法，可选值：{', '.join(sorted(VALID_CONDITIONS))}")
        return v

    @model_validator(mode="after")
    def check_price_le_original(self) -> "BookUpdate":
        # 如果同时提供了 original_price 和 price，校验 price <= original_price
        orig = self.original_price
        pr = self.price
        if orig is not None and pr is not None and pr > orig:
            raise ValueError("售价不能高于原价")
        return self


class BookResponse(BaseModel):
    """书籍响应模型。"""
    id: int
    seller_id: int
    title: str
    author: str
    isbn: Optional[str] = None
    category: str
    original_price: float
    price: float
    condition: str
    description: Optional[str] = None
    cover_image: Optional[str] = None
    status: str
    view_count: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    review_reason: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    reviewer_id: Optional[int] = None
    seller: Optional[UserResponse] = None

    class Config:
        from_attributes = True
        # 时间字段序列化为 ISO 格式
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None,
        }


class BookListResponse(BaseModel):
    """分页书籍列表响应。"""
    items: list[BookResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    status_filter: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def compute_total_pages(cls, data: Any) -> Any:
        if isinstance(data, dict):
            total = data.get("total", 0)
            page_size = data.get("page_size", 20)
            data["total_pages"] = ceil(total / page_size) if page_size > 0 else 0
        return data


class BookSearchParams(BaseModel):
    """书籍搜索查询参数。"""
    keyword: Optional[str] = Field(None, description="关键词（模糊搜索标题和作者）")
    category: Optional[str] = Field(None, description="分类")
    min_price: Optional[float] = Field(None, ge=0, description="最低价格")
    max_price: Optional[float] = Field(None, ge=0, description="最高价格")
    condition: Optional[str] = Field(None, description="成色")
    sort_by: Optional[str] = Field("created_at", description="排序字段")
    sort_order: Optional[str] = Field("desc", description="排序方向")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页条数")
