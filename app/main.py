import sys
import os

# Ensure the parent directory (BookCycle) is in the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from app.core.config import settings
from app.core.exceptions import global_exception_handler
from app.api.v1.router import router as api_v1_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

# -- CORS Middleware (allow all origins) --
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -- Global Exception Handler --
app.add_exception_handler(Exception, global_exception_handler)

# -- Ensure uploads directory exists --
os.makedirs(os.path.join(settings.UPLOAD_DIR, "books"), exist_ok=True)

# -- Mount static files for uploads --
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# -- Register API Router --
app.include_router(api_v1_router, prefix='/api/v1')

# -- Health Check --
@app.get("/health")
async def health():    
    return {"code": 200, "message": "ok", "data": None}

# No code needed for the main.py file. The [BLANK] should be left empty.