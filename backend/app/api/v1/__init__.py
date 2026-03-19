from fastapi import APIRouter
from app.api.v1 import auth, novels, generation, chapters, dialogue, uploads, search, exports, users
from fastapi.staticfiles import StaticFiles
from pathlib import Path

api_router = APIRouter()

# Include all v1 API routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(novels.router, prefix="/novels", tags=["Novels"])
api_router.include_router(generation.router, prefix="/generation", tags=["Generation"])
api_router.include_router(chapters.router, prefix="/novels/{novel_id}/chapters", tags=["Chapters"])
api_router.include_router(dialogue.router, prefix="/novels/{novel_id}/dialogue", tags=["Dialogue"])
api_router.include_router(uploads.router, prefix="/uploads", tags=["File Uploads"])
api_router.include_router(search.router, prefix="/search", tags=["Search"])
api_router.include_router(exports.router, prefix="/exports", tags=["Exports"])
