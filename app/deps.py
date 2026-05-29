from typing import Optional


from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import verify_token
from app.database import get_db  # noqa: F401
from app.models import Book, User

# OAuth2 Bearer token 方案
oauth2_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
    required: bool = True,
) -> Optional[User]:
    """获取当前登录用户。

    流程：
        1. 从请求头提取 Bearer token。
        2. 验证 token 并解析 payload。
        3. 从 payload 中获取用户 ID。
        4. 查询数据库获取用户对象。
        5. 若用户不存在或未激活，抛出 401 异常。

    Args:
        required: 是否必须登录。为 False 时未登录返回 None 而不报错。

    Returns:
        User 对象或 None（required=False 时）。

    Raises:
        HTTPException 401: token 无效、用户不存在或未激活（required=True 时）。
    """
    # 1. 检查是否有 token
    if credentials is None:
        if not required:
            return None
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials

    # 2. 验证 token
    payload = verify_token(token)
    if payload is None:
        if not required:
            return None
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的 token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. 获取用户 ID
    user_id: int | None = payload.get("sub")
    if user_id is None:
        if not required:
            return None
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="token 中缺少用户标识",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        if not required:
            return None
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的用户标识",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 4. 查询数据库
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        if not required:
            return None
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 5. 检查用户是否激活
    if not user.is_active:
        if not required:
            return None
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户已被禁用",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """获取当前管理员用户。

    在 get_current_user 基础上额外校验 role == "admin"。

    Returns:
        User 对象（role 为 "admin"）。

    Raises:
        HTTPException 403: 当前用户不是管理员。
    """
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足，仅管理员可操作",
        )
    return current_user


async def get_owner_or_admin(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Book:
    """获取书籍并校验所有权或管理员权限。

    查询指定 ID 的书籍（未软删除的），如果不存在返回 404。
    校验当前用户是卖家本人或管理员，不满足返回 403。

    Returns:
        Book 对象（注入到路由函数中）。

    Raises:
        HTTPException 404: 书籍不存在。
        HTTPException 403: 无权操作此书籍。
    """
    book = db.query(Book).filter(Book.id == book_id, Book.deleted_at.is_(None)).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="书籍不存在",
        )
    if book.seller_id != current_user.id and current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作此书籍",
        )
    return book


class PermissionChecker:
    """声明式权限检查器。

    使用示例：
        admin_only = PermissionChecker(["admin", "super_admin"])
        router.get("/admin/stats", dependencies=[Depends(admin_only)])
    """

    def __init__(self, required_roles: list[str] = None):
        self.required_roles = required_roles or []

    async def __call__(
        self,
        current_user: User = Depends(get_current_user),
    ) -> User:
        if self.required_roles and current_user.role not in self.required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"需要以下角色之一: {self.required_roles}",
            )
        return current_user
