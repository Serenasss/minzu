from datetime import datetime
from math import ceil
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin_user, get_current_user
from app.models import Book, ReviewLog, User
from app.schemas.book import BookResponse
from app.schemas.review import (
    BatchReviewRequest,
    PendingBookItem,
    ReviewAction,
    ReviewListResponse,
    ReviewLogListResponse,
    ReviewLogResponse,
    ReviewStatsResponse,
)
from app.schemas.user import UserResponse

router = APIRouter()


def _mask_phone(phone: str) -> str:
    """脱敏手机号，中间 4 位变 ****。"""
    if len(phone) == 11:
        return phone[:3] + "****" + phone[7:]
    return phone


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


# ---------- 1. 待审核书籍列表 ----------

@router.get("/pending")
def get_pending_books(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """获取待审核书籍列表（管理员）。"""
    query = db.query(Book).filter(
        Book.status == "pending",
        Book.deleted_at.is_(None),
    ).order_by(Book.created_at.asc())

    total = query.count()
    total_pages = ceil(total / page_size) if page_size > 0 else 0
    books = query.offset((page - 1) * page_size).limit(page_size).all()

    now = datetime.now()
    items = []
    for b in books:
        seller_nickname = b.seller.nickname if b.seller else ""
        seller_phone = _mask_phone(b.seller.phone) if b.seller else ""
        pending_hours = 0
        if b.created_at:
            pending_hours = int((now - b.created_at).total_seconds() / 3600)
        items.append(PendingBookItem(
            id=b.id,
            title=b.title,
            author=b.author,
            isbn=b.isbn,
            category=b.category,
            original_price=b.original_price,
            price=b.price,
            condition=b.condition,
            description=b.description,
            cover_image=b.cover_image,
            status=b.status,
            view_count=b.view_count,
            created_at=b.created_at,
            updated_at=b.updated_at,
            seller_nickname=seller_nickname,
            seller_phone=seller_phone,
            pending_hours=pending_hours,
        ))

    return {
        "code": 200,
        "message": "success",
        "data": ReviewListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            pending_count=total,
        ).model_dump(),
    }


# ---------- 2. 审核通过 ----------

@router.post("/{book_id}/approve")
def approve_book(
    book_id: int,
    body: ReviewAction,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """审核通过书籍。"""
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")
    if book.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"当前状态为 {book.status}，仅待审核（pending）状态的书籍可以审核通过",
        )

    old_status = book.status
    book.status = "approved"
    book.reviewed_at = func.now()
    book.reviewer_id = current_admin.id
    book.review_reason = body.reason or ""

    _record_review_log(db, book_id, current_admin.id, "approve", old_status, "approved", body.reason or "")
    db.commit()
    db.refresh(book)

    return {
        "code": 200,
        "message": "审核通过",
        "data": _book_to_response(book).model_dump(),
    }


# ---------- 3. 审核拒绝 ----------

@router.post("/{book_id}/reject")
def reject_book(
    book_id: int,
    body: ReviewAction,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """审核拒绝书籍。"""
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")
    if book.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"当前状态为 {book.status}，仅待审核（pending）状态的书籍可以拒绝",
        )
    if not body.reason:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="拒绝时必须填写审核意见（reason）",
        )

    old_status = book.status
    book.status = "rejected"
    book.reviewed_at = func.now()
    book.reviewer_id = current_admin.id
    book.review_reason = body.reason

    _record_review_log(db, book_id, current_admin.id, "reject", old_status, "rejected", body.reason)
    db.commit()
    db.refresh(book)

    return {
        "code": 200,
        "message": "已拒绝",
        "data": _book_to_response(book).model_dump(),
    }


# ---------- 4. 批量审核 ----------

@router.post("/batch")
def batch_review(
    body: BatchReviewRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """批量审核书籍。"""
    success_count = 0
    failed_ids = []

    for bid in body.book_ids:
        try:
            book = db.query(Book).filter(Book.id == bid, Book.deleted_at.is_(None)).first()
            if not book or book.status != "pending":
                failed_ids.append(bid)
                continue

            old_status = book.status
            new_status = body.action  # "approve" or "reject"
            if new_status == "approve":
                new_status = "approved"
            elif new_status == "reject":
                new_status = "rejected"

            book.status = new_status
            book.reviewed_at = func.now()
            book.reviewer_id = current_admin.id
            book.review_reason = body.reason or ""

            _record_review_log(db, bid, current_admin.id, body.action, old_status, new_status, body.reason or "")
            success_count += 1
        except Exception:
            failed_ids.append(bid)

    db.commit()

    return {
        "code": 200,
        "message": f"批量审核完成，成功 {success_count}，失败 {len(failed_ids)}",
        "data": {
            "success_count": success_count,
            "failed_count": len(failed_ids),
            "failed_ids": failed_ids,
        },
    }


# ---------- 5. 审核统计 ----------

@router.get("/stats")
def get_review_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """获取审核统计信息。"""
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    pending_count = db.query(Book).filter(
        Book.status == "pending",
        Book.deleted_at.is_(None),
    ).count()

    today_approved = db.query(ReviewLog).filter(
        ReviewLog.action == "approve",
        ReviewLog.created_at >= today_start,
    ).count()

    today_rejected = db.query(ReviewLog).filter(
        ReviewLog.action == "reject",
        ReviewLog.created_at >= today_start,
    ).count()

    total_reviewed = db.query(ReviewLog).filter(
        ReviewLog.action.in_(["approve", "reject"]),
    ).count()

    return {
        "code": 200,
        "message": "success",
        "data": ReviewStatsResponse(
            pending_count=pending_count,
            today_approved=today_approved,
            today_rejected=today_rejected,
            total_reviewed=total_reviewed,
        ).model_dump(),
    }


# ---------- 6. 审核日志列表 ----------

@router.get("/logs")
def get_review_logs(
    book_id: Optional[int] = Query(None, description="按书籍 ID 过滤"),
    reviewer_id: Optional[int] = Query(None, description="按审核人 ID 过滤"),
    action: Optional[str] = Query(None, description="按操作类型过滤"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """获取审核日志列表（管理员）。"""
    query = db.query(ReviewLog)

    if book_id:
        query = query.filter(ReviewLog.book_id == book_id)
    if reviewer_id:
        query = query.filter(ReviewLog.reviewer_id == reviewer_id)
    if action:
        query = query.filter(ReviewLog.action == action)

    total = query.count()
    total_pages = ceil(total / page_size) if page_size > 0 else 0
    logs = query.order_by(ReviewLog.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()

    items = []
    for log in logs:
        reviewer_name = log.reviewer.nickname if log.reviewer else ""
        items.append(ReviewLogResponse(
            id=log.id,
            book_id=log.book_id,
            reviewer_id=log.reviewer_id,
            action=log.action,
            status_from=log.status_from,
            status_to=log.status_to,
            reason=log.reason,
            created_at=log.created_at,
            reviewer_name=reviewer_name,
        ))

    return {
        "code": 200,
        "message": "success",
        "data": ReviewLogListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        ).model_dump(),
    }


# ---------- 7. 单本书的审核历史 ----------

@router.get("/logs/{book_id}")
def get_book_review_logs(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取某本书的审核历史（卖家或管理员可查看）。"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="书籍不存在")

    # 权限校验：卖家本人或管理员
    if book.seller_id != current_user.id and current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权查看此书籍的审核历史",
        )

    logs = db.query(ReviewLog).filter(
        ReviewLog.book_id == book_id
    ).order_by(ReviewLog.created_at.asc()).all()

    items = []
    for log in logs:
        reviewer_name = log.reviewer.nickname if log.reviewer else ""
        items.append(ReviewLogResponse(
            id=log.id,
            book_id=log.book_id,
            reviewer_id=log.reviewer_id,
            action=log.action,
            status_from=log.status_from,
            status_to=log.status_to,
            reason=log.reason,
            created_at=log.created_at,
            reviewer_name=reviewer_name,
        ))

    return {
        "code": 200,
        "message": "success",
        "data": items,
    }
