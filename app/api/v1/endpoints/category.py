from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin_user, get_current_user
from app.models import Book, Category, User
from app.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryTreeNode,
    CategoryUpdate,
)
from app.schemas.common import ResponseModel

router = APIRouter()


# ---------- 工具函数 ----------

def _get_descendant_ids(category_id: int, all_categories: list[Category]) -> set[int]:
    """递归获取某个分类的所有子孙节点 ID。"""
    descendant_ids = set()
    for cat in all_categories:
        if cat.parent_id == category_id:
            descendant_ids.add(cat.id)
            descendant_ids |= _get_descendant_ids(cat.id, all_categories)
    return descendant_ids


def _build_tree(
    all_cats: list[Category],
    book_counts: dict[int, int],
) -> list[CategoryTreeNode]:
    """将扁平分类列表转换为树形结构。

    1. 构建 id -> CategoryTreeNode 映射
    2. 将每个节点挂到父节点的 children 下
    3. 返回顶层节点列表（parent_id IS NULL）
    """
    node_map: dict[int, CategoryTreeNode] = {}

    # 构建所有节点
    for cat in all_cats:
        children_count = sum(
            1 for c in all_cats if c.parent_id == cat.id
        )
        node_map[cat.id] = CategoryTreeNode(
            id=cat.id,
            name=cat.name,
            slug=cat.slug,
            parent_id=cat.parent_id,
            icon=cat.icon,
            sort_order=cat.sort_order,
            is_active=cat.is_active,
            children_count=children_count,
            book_count=book_counts.get(cat.id, 0),
            children=[],
        )

    # 组装树形结构
    roots: list[CategoryTreeNode] = []
    for cat in all_cats:
        node = node_map[cat.id]
        if cat.parent_id is None:
            roots.append(node)
        else:
            parent = node_map.get(cat.parent_id)
            if parent is not None:
                parent.children.append(node)

    # 每个节点的 children 按 sort_order 排序
    def sort_children(node: CategoryTreeNode):
        node.children.sort(key=lambda x: (x.sort_order, x.id))
        for child in node.children:
            sort_children(child)

    for root in roots:
        sort_children(root)

    # 根节点按 sort_order 排序
    roots.sort(key=lambda x: (x.sort_order, x.id))
    return roots


def _compute_levels(categories: list[Category]) -> dict[int, int]:
    """计算每个分类的层级深度（从 0 开始）。"""
    level_map: dict[int, int] = {}
    cat_map = {cat.id: cat for cat in categories}

    def get_level(cat_id: int) -> int:
        if cat_id in level_map:
            return level_map[cat_id]
        cat = cat_map.get(cat_id)
        if cat is None:
            return 0
        if cat.parent_id is None:
            level = 0
        else:
            level = get_level(cat.parent_id) + 1
        level_map[cat_id] = level
        return level

    for cat in categories:
        get_level(cat.id)

    return level_map


def _check_sort_order_unique(
    db: Session,
    sort_order: int,
    parent_id: Optional[int],
    exclude_id: Optional[int] = None,
):
    """校验同一父级下 sort_order 是否唯一。

    Args:
        db: 数据库 Session
        sort_order: 要检查的排序值
        parent_id: 父分类 ID（None 表示顶级分类）
        exclude_id: 排除的分类 ID（编辑时排除自身）
    """
    query = db.query(Category).filter(
        Category.deleted_at.is_(None),
        Category.parent_id == parent_id,
        Category.sort_order == sort_order,
    )
    if exclude_id is not None:
        query = query.filter(Category.id != exclude_id)
    conflict = query.first()
    if conflict:
        parent_hint = f"（父分类 ID: {parent_id}）" if parent_id is not None else "（顶级分类）"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"排序值 {sort_order} 已被同一层级下的其他分类使用{parent_hint}，请使用其他值",
        )


# ---------- 1. 创建分类 ----------

@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(
    cat_in: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """创建分类（管理员）。"""
    # 自动处理 slug：如果 slug 重复则加后缀
    slug = cat_in.slug
    existing = db.query(Category).filter(Category.slug == slug).first()
    if existing:
        # slug 重复时自动加数字后缀
        counter = 1
        while db.query(Category).filter(Category.slug == f"{slug}-{counter}").first():
            counter += 1
        slug = f"{slug}-{counter}"

    # 校验 parent_id 存在性
    if cat_in.parent_id is not None:
        parent = db.query(Category).filter(
            Category.id == cat_in.parent_id,
            Category.deleted_at.is_(None),
        ).first()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="父分类不存在",
            )

    # 校验同一父级下 sort_order 唯一性
    _check_sort_order_unique(db, cat_in.sort_order, cat_in.parent_id, None)

    category = Category(
        name=cat_in.name,
        slug=slug,
        parent_id=cat_in.parent_id,
        icon=cat_in.icon,
        sort_order=cat_in.sort_order,
    )
    db.add(category)
    db.commit()
    db.refresh(category)

    return ResponseModel(
        code=201,
        message="创建成功",
        data=_cat_to_response(category, db),
    )


# ---------- 2. 获取分类树 ----------

@router.get("")
def get_category_tree(
    db: Session = Depends(get_db),
):
    """获取分类树（无需登录）。"""
    # 查询所有未删除、启用的分类
    all_cats = db.query(Category).filter(
        Category.deleted_at.is_(None),
        Category.is_active == True,
    ).order_by(Category.sort_order.asc(), Category.id.asc()).all()

    # 统计每个分类下的书籍数量（books 表中 category 字段匹配分类 name）
    # 注意：当前 Book.category 存的是分类名称，所以按 name 统计
    book_count_rows = (
        db.query(Book.category, func.count(Book.id))
        .filter(Book.deleted_at.is_(None), Book.status.in_(["approved", "sold"]))
        .group_by(Book.category)
        .all()
    )
    book_counts: dict[int, int] = {}
    name_to_id = {cat.name: cat.id for cat in all_cats}
    for cat_name, count in book_count_rows:
      
        cid = name_to_id.get(cat_name)
        if cid is not None:
            book_counts[cid] = count

    # 构建树
    tree = _build_tree(all_cats, book_counts)

    return ResponseModel(
        code=200,
        message="success",
        data=tree,
    )


# ---------- 3. 获取扁平分类列表 ----------

@router.get("/flat")
def get_flat_category_list(
    db: Session = Depends(get_db),
):
    """获取扁平分类列表（无需登录），用于下拉选择。"""
    all_cats = db.query(Category).filter(
        Category.deleted_at.is_(None),
        Category.is_active == True,
    ).order_by(Category.sort_order.asc(), Category.id.asc()).all()

    # 计算层级
    levels = _compute_levels(all_cats)

    # 统计书籍数量
    book_count_rows = (
        db.query(Book.category, func.count(Book.id))
        .filter(Book.deleted_at.is_(None), Book.status.in_(["approved", "sold"]))
        .group_by(Book.category)
        .all()
    )
    name_to_book_count = {name: count for name, count in book_count_rows}
    name_to_id = {cat.name: cat.id for cat in all_cats}

    cats_resp = []
    for cat in all_cats:
        children_count = sum(1 for c in all_cats if c.parent_id == cat.id)
        cid = cat.id
        book_count = 0
        # 统计该分类及其所有子分类下的书
        descendant_ids = _get_descendant_ids(cat.id, all_cats)
        all_ids = {cat.id} | descendant_ids
        for cid_in_set in all_ids:
            cat_name = next((c.name for c in all_cats if c.id == cid_in_set), None)
            if cat_name:
                book_count += name_to_book_count.get(cat_name, 0)

        cats_resp.append(CategoryResponse(
            id=cat.id,
            name=cat.name,
            slug=cat.slug,
            parent_id=cat.parent_id,
            icon=cat.icon,
            sort_order=cat.sort_order,
            is_active=cat.is_active,
            created_at=cat.created_at,
            updated_at=cat.updated_at,
            children_count=children_count,
            book_count=book_count,
            level=levels.get(cat.id, 0),
        ))

    return ResponseModel(
        code=200,
        message="success",
        data=cats_resp,
    )


# ---------- 4. 分类详情 ----------

@router.get("/{category_id}")
def get_category_detail(
    category_id: int,
    db: Session = Depends(get_db),
):
    """获取单个分类详情（无需登录）。"""
    cat = db.query(Category).filter(
        Category.id == category_id,
        Category.deleted_at.is_(None),
    ).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")

    return ResponseModel(
        code=200,
        message="success",
        data=_cat_to_response(cat, db),
    )


# ---------- 5. 编辑分类 ----------

@router.put("/{category_id}")
def update_category(
    category_id: int,
    cat_in: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """编辑分类（管理员）。"""
    cat = db.query(Category).filter(
        Category.id == category_id,
        Category.deleted_at.is_(None),
    ).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")

    # 校验：parent_id 不能设为自己
    if cat_in.parent_id is not None and cat_in.parent_id == category_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="父分类不能设为自己",
        )

    # 校验：parent_id 不能设为自己的子孙节点（防止循环引用）
    if cat_in.parent_id is not None:
        all_cats = db.query(Category).filter(Category.deleted_at.is_(None)).all()
        descendant_ids = _get_descendant_ids(category_id, all_cats)
        if cat_in.parent_id in descendant_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="父分类不能设为自己的子孙节点",
            )

        # 校验父分类存在
        parent = db.query(Category).filter(
            Category.id == cat_in.parent_id,
            Category.deleted_at.is_(None),
        ).first()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="父分类不存在",
            )

    # 校验 slug 唯一性（排除自身）
    if cat_in.slug is not None and cat_in.slug != cat.slug:
        conflict = db.query(Category).filter(
            Category.slug == cat_in.slug,
            Category.id != category_id,
        ).first()
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="slug 已被其他分类使用",
            )

    # Partial update
    update_data = cat_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(cat, field, value)

    # 如果修改了 sort_order 或 parent_id，校验同一父级下 sort_order 唯一性
    if "sort_order" in update_data:
        new_parent_id = update_data.get("parent_id", cat.parent_id)
        _check_sort_order_unique(db, cat.sort_order, new_parent_id, category_id)

    db.commit()
    db.refresh(cat)

    return ResponseModel(
        code=200,
        message="更新成功",
        data=_cat_to_response(cat, db),
    )


# ---------- 6. 软删除分类 ----------

@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """软删除分类（管理员），同时软删除所有子分类。"""
    cat = db.query(Category).filter(
        Category.id == category_id,
        Category.deleted_at.is_(None),
    ).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")

    # 获取所有子分类（递归）
    all_cats = db.query(Category).filter(Category.deleted_at.is_(None)).all()
    descendant_ids = _get_descendant_ids(category_id, all_cats)

    # 软删除所有子孙节点
    now = func.now()
    ids_to_delete = [category_id] + sorted(descendant_ids)
    db.query(Category).filter(Category.id.in_(ids_to_delete)).update(
        {Category.deleted_at: now, Category.is_active: False},
        synchronize_session="fetch",
    )
    db.commit()

    return ResponseModel(
        code=200,
        message=f"删除成功，已同时删除 {len(descendant_ids)} 个子分类",
        data=None,
    )


# ---------- 7. 启用/禁用分类 ----------

@router.put("/{category_id}/toggle")
def toggle_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """启用/禁用分类（管理员）。"""
    cat = db.query(Category).filter(
        Category.id == category_id,
        Category.deleted_at.is_(None),
    ).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")

    cat.is_active = not cat.is_active
    db.commit()

    return ResponseModel(
        code=200,
        message="操作成功",
        data={"is_active": cat.is_active},
    )


# ---------- 8. 拖拽批量排序（管理员） ----------

class CategoryResortItem(BaseModel):
    """批量排序中的单个分类排序项。"""
    id: int
    sort_order: int


@router.put("/resort/batch")
def resort_categories(
    items: list[CategoryResortItem],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """批量更新分类排序（拖拽排序时使用）。

    接收同层级下所有节点的 id 和期望的 sort_order 列表，
    一次性写入数据库，并校验同一父级下 sort_order 无重复。
    """
    if not items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="排序列表不能为空",
        )

    # 获取所有涉及的分类
    ids = [item.id for item in items]
    cats = db.query(Category).filter(
        Category.id.in_(ids),
        Category.deleted_at.is_(None),
    ).all()
    cat_map = {cat.id: cat for cat in cats}

    if len(cats) != len(ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="部分分类不存在或已被删除",
        )

    # 校验所有分类属于同一个父级
    parent_ids = {cat.parent_id for cat in cats}
    if len(parent_ids) > 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="批量排序的分类必须属于同一层级",
        )

    parent_id = parent_ids.pop()

    # 校验 sort_order 在本次提交中无重复
    sort_orders = [item.sort_order for item in items]
    if len(sort_orders) != len(set(sort_orders)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="排序值不能重复",
        )

    # 校验不与数据库中其他（未在此列表中的）同层级分类冲突
    existing_conflict = db.query(Category).filter(
        Category.deleted_at.is_(None),
        Category.parent_id == parent_id,
        Category.sort_order.in_(sort_orders),
        ~Category.id.in_(ids),
    ).first()
    if existing_conflict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"排序值 {existing_conflict.sort_order} 已被其他分类使用",
        )

    # 批量更新
    for item in items:
        cat = cat_map[item.id]
        cat.sort_order = item.sort_order
    db.commit()

    return ResponseModel(
        code=200,
        message="排序更新成功",
        data=None,
    )


# ---------- 辅助函数：ORM -> Response ----------

def _cat_to_response(cat: Category, db: Session) -> CategoryResponse:
    """将 Category ORM 转换为 CategoryResponse，附带统计信息。"""
    # 子分类数量
    children_count = db.query(Category).filter(
        Category.parent_id == cat.id,
        Category.deleted_at.is_(None),
    ).count()

    # 书籍数量（通过分类名称匹配）
    book_count = db.query(Book).filter(
        Book.category == cat.name,
        Book.deleted_at.is_(None),
                Book.status.in_(["approved", "sold"]),
      ).count()

    # 层级深度
    level = _compute_category_level(cat.id, db)

    return CategoryResponse(
        id=cat.id,
        name=cat.name,
        slug=cat.slug,
        parent_id=cat.parent_id,
        icon=cat.icon,
        sort_order=cat.sort_order,
        is_active=cat.is_active,
        created_at=cat.created_at,
        updated_at=cat.updated_at,
        children_count=children_count,
        book_count=book_count,
        level=level,
    )


def _compute_category_level(cat_id: int, db: Session) -> int:
    """计算分类的层级深度。"""
    level = 0
    current = db.query(Category).filter(Category.id == cat_id).first()
    while current and current.parent_id is not None:
        level += 1
        current = db.query(Category).filter(Category.id == current.parent_id).first()
    return level
