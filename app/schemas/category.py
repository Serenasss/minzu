from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class CategoryCreate(BaseModel):
    """创建分类请求模型。"""
    name: str = Field(..., min_length=1, max_length=50, description="分类名称")
    slug: Optional[str] = Field(None, min_length=1, max_length=50, description="URL 标识，不传则自动从名称生成")
    parent_id: Optional[int] = Field(None, description="父分类 ID")
    icon: Optional[str] = Field(None, max_length=200, description="图标")
    sort_order: int = Field(0, description="排序权重")

    @model_validator(mode="before")
    @classmethod
    def auto_generate_slug(cls, data: Any) -> Any:
        """如果未传 slug，自动从 name 生成。"""
        if isinstance(data, dict):
            slug = data.get("slug")
            name = data.get("name", "")
            if not slug and name:
                # 尝试提取英文/数字部分
                en_part = re.sub(r"[^a-zA-Z0-9]", "", name)
                if en_part:
                    generated = en_part.lower()
                else:
                    # 全中文名称，使用 "cat-{hash}" 格式
                    import hashlib
                    short_hash = hashlib.md5(name.encode()).hexdigest()[:6]
                    generated = f"cat-{short_hash}"
                data["slug"] = generated
        return data


class CategoryUpdate(BaseModel):
    """编辑分类请求模型（所有字段可选）。"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    slug: Optional[str] = Field(None, min_length=1, max_length=50, pattern=r"^[a-z0-9\-]+$")
    parent_id: Optional[int] = Field(None)
    icon: Optional[str] = Field(None, max_length=200)
    sort_order: Optional[int] = Field(None)
    is_active: Optional[bool] = Field(None)


class CategoryResponse(BaseModel):
    """扁平分类响应模型。"""
    id: int
    name: str
    slug: str
    parent_id: Optional[int] = None
    icon: Optional[str] = None
    sort_order: int = 0
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    children_count: int = 0
    book_count: int = 0
    level: int = 0  # 层级深度（扁平列表缩进用）

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None,
        }


class CategoryTreeNode(BaseModel):
    """树形分类节点。"""
    id: int
    name: str
    slug: str
    parent_id: Optional[int] = None
    icon: Optional[str] = None
    sort_order: int = 0
    is_active: bool = True
    children_count: int = 0
    book_count: int = 0
    children: list[CategoryTreeNode] = []

    class Config:
        from_attributes = True
