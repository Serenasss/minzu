from math import ceil
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin_user
from app.models import Book, ReviewLog, User
from app.schemas.common import ResponseModel
from app.schemas.user import UserResponse, UserRoleUpdate

router = APIRouter()


def _mask_phone(phone: str) -> str:
    """脱敏手机号，中间 4 位变 ****。"""
    if len(phone) == 11:
        return phone[:3] + "****" + phone[7:]
    return phone


# ---------- 用户管理 ----------

@router.get("/users")
def get_users(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    role: Optional[str] = Query(None, description="按角色过滤"),
    keyword: Optional[str] = Query(None, description="搜索手机号或昵称"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """用户列表（管理员）。"""
    query = db.query(User)

    if role:
        query = query.filter(User.role == role)
    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            (User.phone.like(like_pattern)) | (User.nickname.like(like_pattern))
        )

    query = query.order_by(User.created_at.desc())
    total = query.count()
    total_pages = ceil(total / page_size) if page_size > 0 else 0
    users = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for u in users:
        resp = UserResponse.model_validate(u)
        items.append(resp)

    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [item.model_dump() for item in items],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        },
    }


@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    body: UserRoleUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """修改用户角色（管理员可操作）。"""
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能修改自己的角色",
        )

    if body.role not in ("user", "admin"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="角色值不合法，仅支持 user/admin",
        )

    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    # 如果要将最后一个管理员降级，阻止
    if target.role == "admin" and body.role == "user":
        admin_count = db.query(User).filter(User.role == "admin").count()
        if admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能将最后一个管理员降级",
            )

    target.role = body.role
    db.commit()
    db.refresh(target)

    return {
        "code": 200,
        "message": "角色更新成功",
        "data": UserResponse.model_validate(target).model_dump(),
    }


# ---------- 系统统计 ----------

@router.get("/stats")
def get_admin_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """系统概览统计（管理员）。"""
    total_users = db.query(User).count()
    total_books = db.query(Book).count()
    approved_books = db.query(Book).filter(Book.status == "approved").count()
    pending_books = db.query(Book).filter(Book.status == "pending", Book.deleted_at.is_(None)).count()
    sold_books = db.query(Book).filter(Book.status == "sold").count()
    total_reviewed = db.query(ReviewLog).filter(
        ReviewLog.action.in_(["approve", "reject"]),
    ).count()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_users": total_users,
            "total_books": total_books,
            "approved_books": approved_books,
            "pending_books": pending_books,
            "sold_books": sold_books,
            "total_reviewed": total_reviewed,
        },
    }

