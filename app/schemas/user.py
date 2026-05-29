from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    """用户注册请求模型。"""
    phone: str = Field(..., pattern=r"^\d{11}$", description="11 位手机号")
    password: str = Field(..., min_length=6, max_length=128, description="密码，6 位以上")


class UserLogin(BaseModel):
    """用户登录请求模型。"""
    phone: str = Field(..., description="手机号")
    password: str = Field(..., description="密码")


class TokenResponse(BaseModel):
    """Token 响应模型。"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """用户信息响应模型（不返回 password_hash）。"""
    id: int
    phone: str
    nickname: str
    role: str
    credit_score: int
    is_active: bool = True
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserRoleUpdate(BaseModel):
    """用户角色更新请求。"""
    role: str = Field(..., description="目标角色：user/admin")
