# router.py
from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.book import router as book_router
from app.api.v1.endpoints.category import router as category_router
from app.api.v1.endpoints.tags import router as tags_router
from app.api.v1.endpoints.search import router as search_router
from app.api.v1.endpoints.admin import router as admin_router
from app.api.v1.endpoints.favorites import router as favorites_router
from app.api.v1.endpoints.review import router as review_router

router = APIRouter()

router.include_router(auth_router, prefix="/auth", tags=["Auth"])
router.include_router(book_router, prefix="/books", tags=["书籍管理"])
router.include_router(category_router, prefix="/categories", tags=["分类管理"])
router.include_router(tags_router, prefix="/tags", tags=["Tags"])
router.include_router(search_router, prefix="/search", tags=["Search"])
router.include_router(admin_router, prefix="/admin", tags=["管理后台"])
router.include_router(favorites_router, prefix="/favorites", tags=["Favorites"])
router.include_router(review_router, prefix="/review", tags=["审核管理"])
