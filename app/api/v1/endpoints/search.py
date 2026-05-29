# search.py
from math import ceil
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Book
from app.schemas.book import BookListResponse, BookResponse
from app.schemas.common import ResponseModel
from app.schemas.user import UserResponse

router = APIRouter()


def _book_to_response(book: Book) -> BookResponse:
    """将 Book ORM 对象转换为 BookResponse。"""
    seller_resp = None
    if book.seller:
        seller_resp = UserResponse.model_validate(book.seller)
    return BookResponse(
        id=book.id,
        seller_id=book.seller_id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        category=book.category,
        original_price=book.original_price,
        price=book.price,
        condition=book.condition,
        description=book.description,
        cover_image=book.cover_image,
        status=book.status,
        view_count=book.view_count,
        created_at=book.created_at,
        updated_at=book.updated_at,
        deleted_at=book.deleted_at,
        review_reason=book.review_reason,
        reviewed_at=book.reviewed_at,
        reviewer_id=book.reviewer_id,
        seller=seller_resp,
    )


def _get_paginated_books(
    db: Session,
    query,
    page: int,
    page_size: int,
    status_filter: Optional[str] = None,
) -> BookListResponse:
    """执行分页查询并返回 BookListResponse。"""
    total = query.count()
    total_pages = ceil(total / page_size) if page_size > 0 else 0
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return BookListResponse(
        items=[_book_to_response(b) for b in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        status_filter=status_filter,
    )


@router.get("")
def search_books(
    q: Optional[str] = Query(None, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    sort: Optional[str] = Query("created_at", description="排序字段"),
    category: Optional[str] = Query(None, description="分类名称"),
    category_id: Optional[int] = Query(None, description="分类ID（备用，优先使用 category）"),
    price_min: Optional[float] = Query(None, ge=0, description="最低价格"),
    price_max: Optional[float] = Query(None, ge=0, description="最高价格"),
    condition: Optional[str] = Query(None, description="成色"),
    db: Session = Depends(get_db),
):
    """搜索书籍（无需登录）。"""
    query = db.query(Book).filter(
        Book.deleted_at.is_(None),
        Book.status == "approved",
    )

    # 关键词搜索（标题、作者、ISBN）
    if q:
        like_pattern = f"%{q}%"
        query = query.filter(
            or_(
                Book.title.like(like_pattern),
                Book.author.like(like_pattern),
                Book.isbn.like(like_pattern),
            )
        )

    # 分类过滤（优先使用 category 名称，兼容 category_id）
    if category:
        query = query.filter(Book.category == category)
    elif category_id:
        # 从数据库查找分类名称
        from app.models import Category
        cat = db.query(Category).filter(Category.id == category_id, Category.deleted_at.is_(None)).first()
        if cat:
            query = query.filter(Book.category == cat.name)

    # 价格区间过滤
    if price_min is not None:
        query = query.filter(Book.price >= price_min)
    if price_max is not None:
        query = query.filter(Book.price <= price_max)

    # 成色过滤
    if condition:
        query = query.filter(Book.condition == condition)

    # 排序
    sort_field_map = {
        "created_at": Book.created_at,
        "price": Book.price,
        "view_count": Book.view_count,
    }
    sort_col = sort_field_map.get(sort, Book.created_at)
    query = query.order_by(sort_col.desc())

    return ResponseModel(
        code=200,
        message="success",
        data=_get_paginated_books(db, query, page, page_size, status_filter="approved"),
    )


@router.get("/suggestions")
def search_suggestions(
    q: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db),
):
    """获取搜索建议（无需登录）。"""
    if not q:
        return ResponseModel(code=200, message="success", data=[])
    
    like_pattern = f"%{q}%"
    results = (
        db.query(Book.title)
        .filter(
            Book.deleted_at.is_(None),
            Book.status == "approved",
            or_(
                Book.title.like(like_pattern),
                Book.author.like(like_pattern),
            ),
        )
        .distinct()
        .limit(10)
        .all()
    )
    suggestions = [r[0] for r in results if r[0]]
    return ResponseModel(code=200, message="success", data=suggestions)
