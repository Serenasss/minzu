from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ReviewAction(BaseModel):
    """审核操作请求。"""
    action: str = Field(..., description="操作：approve/reject")
    reason: Optional[str] = Field(None, description="审核意见")


class BatchReviewRequest(BaseModel):
    """批量审核请求。"""
    action: str = Field(..., description="操作：approve/reject")
    book_ids: list[int] = Field(..., min_length=1, description="书籍 ID 列表")
    reason: Optional[str] = Field(None, description="批量审核理由")


class ReviewLogResponse(BaseModel):
    """审核日志响应。"""
    id: int
    book_id: int
    reviewer_id: int
    action: str
    status_from: str
    status_to: str
    reason: Optional[str] = None
    created_at: Optional[datetime] = None
    reviewer_name: str = ""

    class Config:
        from_attributes = True


class ReviewLogListResponse(BaseModel):
    """审核日志分页响应。"""
    items: list[ReviewLogResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

    @staticmethod
    def compute_total_pages(total: int, page_size: int) -> int:
        from math import ceil
        return ceil(total / page_size) if page_size > 0 else 0


class PendingBookItem(BaseModel):
    """待审核列表中的书籍项。"""
    id: int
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
    seller_nickname: str = ""
    seller_phone: str = ""
    pending_hours: int = 0

    class Config:
        from_attributes = True


class ReviewListResponse(BaseModel):
    """待审核列表响应。"""
    items: list[PendingBookItem]
    total: int
    page: int
    page_size: int
    total_pages: int
    pending_count: int = 0


class ReviewStatsResponse(BaseModel):
    """审核统计响应。"""
    pending_count: int = 0
    today_approved: int = 0
    today_rejected: int = 0
    total_reviewed: int = 0


class BookStatusChange(BaseModel):
    """管理员直接修改书籍状态。"""
    status: str = Field(..., description="目标状态：approved/rejected/deleted")
    reason: Optional[str] = Field(None, description="原因")
