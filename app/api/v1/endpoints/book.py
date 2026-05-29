import os
import uuid
from math import ceil
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import get_db
from app.deps import get_current_admin_user, get_current_user
from app.models import Book, BookTagAssociation, ReviewLog, Tag, User
from app.schemas.book import (
    BookCreate,
    BookListResponse,
    BookResponse,
    BookSearchParams,
    BookUpdate,
)
from app.schemas.common import ResponseModel
from app.schemas.user import UserResponse

router = APIRouter()


# ---------- 辅助函数 ----------

def _book_to_response(book: Book) -> BookResponse:
    """将 Book ORM 对象转换为 BookResponse（手动填充 seller）。"""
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


def _record_review_log(
    db: Session,
    book_id: int,
    reviewer_id: int,
    action: str,
    status_from: str,
    status_to: str,
    reason: str = "",
) -> None:
    """记录审核日志。"""
    log = ReviewLog(
        book_id=book_id,
        reviewer_id=reviewer_id,
        action=action,
        status_from=status_from,
        status_to=status_to,
        reason=reason or None,
    )
    db.add(log)


# ---------- 1. 发布书籍 ----------

@router.post("", status_code=status.HTTP_201_CREATED)
def create_book(
    book_in: BookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """发布书籍（自动设为待审核状态）。"""
    # 检查 ISBN 是否已存在（包括已删除的，因为数据库唯一约束作用于所有行）
    if book_in.isbn:
        existing = db.query(Book).filter(Book.isbn == book_in.isbn).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该 ISBN 已存在",
            )

    book = Book(
        seller_id=current_user.id,
        title=book_in.title,
        author=book_in.author,
        isbn=book_in.isbn,
        category=book_in.category,
        original_price=book_in.original_price,
        price=book_in.price,
        condition=book_in.condition,
        description=book_in.description,
        status="pending",  # 强制设为待审核
    )
    db.add(book)
    db.flush()  # 获取 book.id 但不提交

    # 记录提交审核日志
    _record_review_log(db, book.id, current_user.id, "submit", "", "pending", "")
    db.commit()
    db.refresh(book)

    return ResponseModel(
        code=201,
        message="发布成功，等待管理员审核",
        data=_book_to_response(book),
    )


# ---------- 2. 上传书籍图片 ----------

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.post("/{book_id}/upload-image")
def upload_book_image(
    book_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传书籍图片（仅限卖家本人）。"""
    # 1. 查询书籍
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")

    # 2. 校验权限：仅卖家本人
    if book.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只能给自己的书籍上传图片",
        )

    # 3. 校验文件类型和大小
    # 文件大小校验
    file_content = file.file.read()
    file_size = len(file_content)
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"文件大小不能超过 {settings.MAX_UPLOAD_SIZE // (1024 * 1024)}MB",
        )

    # 文件扩展名校验
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"仅支持 {', '.join(ALLOWED_EXTENSIONS)} 格式的图片",
        )

    # MIME 类型校验
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件类型: {file.content_type}",
        )

    # 4. 确保上传目录存在
    upload_dir = os.path.join(settings.UPLOAD_DIR, "books")
    os.makedirs(upload_dir, exist_ok=True)

    # 5. 生成唯一文件名并保存
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(upload_dir, unique_filename)
    with open(file_path, "wb") as f:
        f.write(file_content)

    # 6. 更新 cover_image 字段（相对路径存储，多图逗号分隔）
    relative_path = f"books/{unique_filename}"
    if book.cover_image:
        book.cover_image = f"{book.cover_image},{relative_path}"
    else:
        book.cover_image = relative_path
    db.commit()

    return ResponseModel(
        code=200,
        message="上传成功",
        data={"cover_image": relative_path},
    )


# ---------- 3. 分页搜索书籍列表 ----------

@router.get("")
def search_books(
    params: BookSearchParams = Depends(),
    db: Session = Depends(get_db),
):
    """分页搜索已审核通过的书籍列表（无需登录）。"""
    query = db.query(Book).filter(
        Book.deleted_at.is_(None),
        Book.status == "approved",
    )

    # 关键词模糊搜索（标题 OR 作者）
    if params.keyword:
        like_pattern = f"%{params.keyword}%"
        query = query.filter(
            or_(Book.title.like(like_pattern), Book.author.like(like_pattern))
        )

    # 分类精确过滤
    if params.category:
        query = query.filter(Book.category == params.category)

    # 价格区间过滤
    if params.min_price is not None:
        query = query.filter(Book.price >= params.min_price)
    if params.max_price is not None:
        query = query.filter(Book.price <= params.max_price)

    # 成色精确过滤
    if params.condition:
        query = query.filter(Book.condition == params.condition)

    # 排序
    sort_column_map = {
        "created_at": Book.created_at,
        "price": Book.price,
        "view_count": Book.view_count,
    }
    sort_col = sort_column_map.get(params.sort_by, Book.created_at)
    if params.sort_order == "asc":
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())

    return ResponseModel(
        code=200,
        message="success",
        data=_get_paginated_books(db, query, params.page, params.page_size, status_filter="approved"),
    )


# ---------- 4. 书籍详情 ----------

@router.get("/{book_id}")
def get_book_detail(
    book_id: int,
    db: Session = Depends(get_db),
):
    """获取书籍详情（无需登录），每次访问 view_count + 1。"""
    book = db.query(Book).filter(
        Book.id == book_id,
        Book.deleted_at.is_(None),
    ).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")

    # 原子更新 view_count
    db.query(Book).filter(Book.id == book_id).update(
        {Book.view_count: Book.view_count + 1},
        synchronize_session="fetch",
    )
    db.commit()
    db.refresh(book)

    return ResponseModel(
        code=200,
        message="success",
        data=_book_to_response(book),
    )


# ---------- 5. 编辑书籍 ----------

@router.put("/{book_id}")
def update_book(
    book_id: int,
    book_in: BookUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """编辑书籍（卖家或管理员）。

    卖家编辑规则：
      - rejected 状态的书籍编辑后自动回到 pending（重新提交审核）
      - approved / pending 状态的书籍编辑后状态不变
      - deleted 状态的书籍不可编辑
    管理员编辑不改变状态。
    """
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")

    # 校验权限
    if book.seller_id != current_user.id and current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权编辑此书籍",
        )

    if book.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已下架的书籍不可编辑",
        )

    # 如果更新 isbn，检查是否与其他书籍冲突（排除自身）
    if book_in.isbn is not None and book_in.isbn != book.isbn:
        conflict = db.query(Book).filter(
            Book.isbn == book_in.isbn,
            Book.id != book_id,
        ).first()
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该 ISBN 已被其他书籍使用",
            )

    old_status = book.status
    update_data = book_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(book, field, value)

    # 卖家编辑：rejected -> pending（重新提交审核）
    is_self = book.seller_id == current_user.id
    if is_self and old_status == "rejected":
        book.status = "pending"
        book.review_reason = None
        book.reviewed_at = None
        book.reviewer_id = None
        _record_review_log(db, book_id, current_user.id, "edit", old_status, "pending", "重新提交审核")
    elif is_self:
        _record_review_log(db, book_id, current_user.id, "edit", old_status, book.status, "")

    db.commit()
    db.refresh(book)

    return ResponseModel(
        code=200,
        message="更新成功",
        data=_book_to_response(book),
    )


# ---------- 6. 软删除（下架） ----------

@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """软删除书籍（卖家或管理员）。"""
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")

    # 校验权限
    if book.seller_id != current_user.id and current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此书籍",
        )

    old_status = book.status
    is_admin = current_user.role.lower() == "admin"
    reason = "管理员下架" if is_admin else "用户自行下架"

    book.deleted_at = func.now()
    book.status = "deleted"

    _record_review_log(db, book_id, current_user.id, "delete", old_status, "deleted", reason)
    db.commit()

    return ResponseModel(
        code=200,
        message="下架成功",
        data=None,
    )


# ---------- 7. 我的书籍列表 ----------

@router.get("/my/list")
def get_my_books(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    status: Optional[str] = Query(None, description="按状态过滤：pending/approved/rejected/sold"),
    include_deleted: Optional[bool] = Query(False, description="是否包含已下架的书籍"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """查看当前用户的所有书籍。"""
    query = db.query(Book).filter(Book.seller_id == current_user.id)
    if not include_deleted:
        query = query.filter(Book.deleted_at.is_(None))
    if status:
        query = query.filter(Book.status == status)
    query = query.order_by(Book.created_at.desc())

    return ResponseModel(
        code=200,
        message="success",
        data=_get_paginated_books(db, query, page, page_size, status_filter=status),
    )


# ---------- 8. 管理员查看所有书籍 ----------

@router.get("/admin/all")
def admin_get_all_books(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    status_filter: Optional[str] = Query(None, description="按状态过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """管理员查看所有书籍（包括已删除的）。"""
    query = db.query(Book).order_by(Book.created_at.desc())

    if status_filter:
        query = query.filter(Book.status == status_filter)

    return ResponseModel(
        code=200,
        message="success",
        data=_get_paginated_books(db, query, page, page_size),
    )


# ---------- 9. 设置书籍标签 ----------

class SetTagsInput(BaseModel):
    tag_ids: list[int]


@router.put("/{book_id}/tags")
def set_book_tags(
    book_id: int,
    data: SetTagsInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """设置书籍标签（卖家或管理员）。"""
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")

    # 校验权限：卖家本人或管理员
    if book.seller_id != current_user.id and current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权设置此书籍的标签",
        )

    # 验证所有 tag_id 都存在
    existing_tags = db.query(Tag).filter(Tag.id.in_(data.tag_ids)).all()
    existing_ids = {t.id for t in existing_tags}
    for tid in data.tag_ids:
        if tid not in existing_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"标签 ID {tid} 不存在",
            )

    # 删除所有旧的关联
    db.query(BookTagAssociation).filter(
        BookTagAssociation.book_id == book_id
    ).delete()

    # 添加新的关联
    for tag_id in data.tag_ids:
        db.add(BookTagAssociation(book_id=book_id, tag_id=tag_id))

    db.commit()

    return ResponseModel(
        code=200,
        message="标签设置成功",
        data={"tag_ids": data.tag_ids},
    )
