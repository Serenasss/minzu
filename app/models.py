from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text, ForeignKey, func, Index
from sqlalchemy.orm import backref, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    phone = Column(String(11), unique=True, nullable=False, index=True, comment="手机号")
    password_hash = Column(String(128), nullable=False, comment="密码哈希")
    nickname = Column(String(32), nullable=False, default="", comment="昵称")
    role = Column(String(16), nullable=False, default="user", comment="角色：user / admin")
    credit_score = Column(Integer, nullable=False, default=100, comment="信用分")
    is_active = Column(Boolean, nullable=False, default=True, comment="是否激活")
    created_at = Column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")

    # 与 Book 的关系
    books = relationship("Book", back_populates="seller", foreign_keys="[Book.seller_id]")


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="卖家 ID")
    title = Column(String(200), nullable=False, comment="书名")
    author = Column(String(100), nullable=False, comment="作者")
    isbn = Column(String(13), nullable=True, unique=True, comment="ISBN 号")
    category = Column(String(50), nullable=False, comment="分类")
    original_price = Column(Float, nullable=False, comment="原价")
    price = Column(Float, nullable=False, comment="售价")
    condition = Column(String(20), nullable=False, comment="成色")
    description = Column(Text, nullable=True, comment="描述")
    cover_image = Column(String(500), nullable=True, comment="封面图片路径（多图逗号分隔）")
    status = Column(String(20), nullable=False, default="pending", comment="状态：pending/approved/rejected/sold/deleted")
    view_count = Column(Integer, nullable=False, default=0, comment="浏览量")
    created_at = Column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")
    deleted_at = Column(DateTime, nullable=True, default=None, comment="软删除时间")
    # 审核相关字段
    review_reason = Column(String(500), nullable=True, default=None, comment="最新审核意见")
    reviewed_at = Column(DateTime, nullable=True, default=None, comment="最后审核时间")
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True, default=None, comment="最后审核人 ID")

    # 关系
    seller = relationship("User", back_populates="books", foreign_keys=[seller_id])
    reviewer = relationship("User", foreign_keys=[reviewer_id])

    # 索引
    __table_args__ = (
        Index("ix_books_deleted_at", "deleted_at"),
    )


class Category(Base):
    """无限级分类（邻接表模型）。"""
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), nullable=False, comment="分类名称")
    slug = Column(String(50), nullable=False, unique=True, comment="URL 友好的唯一标识")
    parent_id = Column(Integer, ForeignKey("categories.id"), nullable=True, default=None, comment="父分类 ID")
    icon = Column(String(200), nullable=True, comment="图标/emoji")
    sort_order = Column(Integer, nullable=False, default=0, comment="排序权重")
    is_active = Column(Boolean, nullable=False, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")
    deleted_at = Column(DateTime, nullable=True, default=None, comment="软删除时间")

    # 自引用关系
    children = relationship(
        "Category",
        backref=backref("parent", remote_side=[id]),
        lazy="selectin",
    )

    # 索引
    __table_args__ = (
        Index("ix_categories_parent_id", "parent_id"),
    )


class ReviewLog(Base):
    """审核日志表。"""
    __tablename__ = "review_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=False, comment="书籍 ID")
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="操作人 ID")
    action = Column(String(20), nullable=False, comment="操作类型：approve/reject/submit/edit/delete")
    status_from = Column(String(20), nullable=False, comment="变更前状态")
    status_to = Column(String(20), nullable=False, comment="变更后状态")
    reason = Column(Text, nullable=True, default=None, comment="审核意见/操作备注")
    created_at = Column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")

    # 关系
    reviewer = relationship("User", backref="review_logs")
    book = relationship("Book", backref="review_logs")

    # 索引
    __table_args__ = (
        Index("idx_review_logs_book_created", "book_id", "created_at"),
    )


class Tag(Base):
    """书籍标签。"""
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True, comment="标签名称")
    created_at = Column(DateTime, default=datetime.now, nullable=False, comment="创建时间")


class BookTagAssociation(Base):
    """书籍-标签 多对多关联表。"""
    __tablename__ = "book_tag_association"

    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), primary_key=True, nullable=False)
    tag_id = Column(Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True, nullable=False)


