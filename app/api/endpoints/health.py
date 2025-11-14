from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/")
async def root():
    return {
        "message": "Welcome to SaveCloud API",
        "version": "1.0.0",
        "description": "Game saves storage service for WebGL applications",
        "endpoints": {
            "documentation": "/docs",
            "redoc": "/redoc",
            "get_save": "GET /saves/{telegram_id}",
            "update_save": "POST /saves/{telegram_id}"
        },
        "status": "operational"
    }

@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "SaveCloud API"
    }