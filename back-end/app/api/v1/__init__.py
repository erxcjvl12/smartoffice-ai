"""API v1 路由聚合"""
from fastapi import APIRouter
from app.api.v1 import auth, auth_extra, users, documents

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(auth_extra.router)
api_router.include_router(users.router)
api_router.include_router(documents.router)
