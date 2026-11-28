from fastapi import APIRouter

from Backend.src.routers.auth_user_router import router as auth_user_router
from Backend.src.routers.course_router import router as course_router
from Backend.src.routers.course_user_router import router as course_user_router
from Backend.src.routers.inscription_status_router import (
    router as inscription_status_router,
)
from Backend.src.routers.modality_router import router as modality_router
from Backend.src.routers.report_router import router as report_router
from Backend.src.routers.role_router import router as role_router
from Backend.src.routers.user_router import router as user_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(role_router)
api_router.include_router(modality_router)
api_router.include_router(inscription_status_router)
api_router.include_router(user_router)
api_router.include_router(course_router)
api_router.include_router(course_user_router)
api_router.include_router(auth_user_router)
api_router.include_router(report_router)

__all__ = [
    "api_router",
    "role_router",
    "modality_router",
    "inscription_status_router",
    "user_router",
    "course_router",
    "course_user_router",
    "auth_user_router",
    "report_router",
]
