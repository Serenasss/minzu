from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin_user
from app.models import Tag, User
from app.schemas.common import ResponseModel

router = APIRouter()


class TagCreate(BaseModel):
    name: str


class TagResponse(BaseModel):
    id: int
    name: str
    created_at: str

    class Config:
        from_attributes = True


@router.get("")
def get_tags(
    db: Session = Depends(get_db),
):
    """获取所有标签（无需登录）。"""
    tags = db.query(Tag).order_by(Tag.created_at.desc()).all()
    return ResponseModel(
        code=200,
        message="success",
        data=[{"id": t.id, "name": t.name, "created_at": t.created_at.isoformat() if t.created_at else None} for t in tags],
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_tag(
    data: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """创建标签（管理员）。"""
    # 检查是否已存在同名标签
    existing = db.query(Tag).filter(Tag.name == data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="标签名称已存在",
        )

    tag = Tag(name=data.name)
    db.add(tag)
    db.commit()
    db.refresh(tag)

    return ResponseModel(
        code=201,
        message="创建成功",
        data={"id": tag.id, "name": tag.name, "created_at": tag.created_at.isoformat() if tag.created_at else None},
    )


@router.delete("/{tag_id}")
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """删除标签（管理员）。"""
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="标签不存在",
        )

    db.delete(tag)
    db.commit()

    return ResponseModel(
        code=200,
        message="删除成功",
        data=None,
    )
