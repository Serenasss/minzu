from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
    verify_token,
)
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas.common import ResponseModel
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse

router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """用户注册。

    检查手机号是否已存在，不存在则创建新用户并返回成功消息。
    """
    # 检查手机号是否已注册
    existing_user = db.query(User).filter(User.phone == user_in.phone).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该手机号已注册",
        )

    # 创建新用户
    hashed = hash_password(user_in.password)
    new_user = User(
        phone=user_in.phone,
        password_hash=hashed,
        nickname=user_in.phone,  # 默认昵称为手机号
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return ResponseModel(
        code=201,
        message="注册成功",
        data=None,
    )


@router.post("/login")
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    """用户登录。

    验证手机号与密码，成功则返回 access_token 和 refresh_token。
    """
    # 查询用户
    user = db.query(User).filter(User.phone == user_in.phone).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 验证密码
    if not verify_password(user_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 检查用户是否激活
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户已被禁用",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 生成 token
    access_token = create_access_token(
        data={"sub": str(user.id), "type": "access"}
    )
    refresh_token = create_refresh_token(
        data={"sub": str(user.id), "type": "refresh"}
    )

    return ResponseModel(
        code=200,
        message="登录成功",
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        ),
    )


@router.post("/refresh")
def refresh_token(request: Request, db: Session = Depends(get_db)):
    """刷新 token。

    从 Authorization: Bearer <refresh_token> 中获取 refresh_token，
    验证 payload 中 type=="refresh"，
    然后生成新的 access_token 和 refresh_token。
    """
    # 1. 从请求头提取 Bearer token
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的 Authorization 头，格式应为: Bearer <token>",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = auth_header.removeprefix("Bearer ").strip()

    # 2. 验证 token
    payload = verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的 refresh_token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. 检查 token type
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="token 类型不是 refresh_token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 4. 获取用户 ID
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="token 中缺少用户标识",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 5. 确认用户仍存在且激活
    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 6. 生成新的 token 对
    new_access_token = create_access_token(
        data={"sub": str(user.id), "type": "access"}
    )
    new_refresh_token = create_refresh_token(
        data={"sub": str(user.id), "type": "refresh"}
    )

    return ResponseModel(
        code=200,
        message="token 刷新成功",
        data=TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
        ),
    )


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息。"""
    return ResponseModel(
        code=200,
        message="success",
        data=UserResponse.model_validate(current_user),
    )
