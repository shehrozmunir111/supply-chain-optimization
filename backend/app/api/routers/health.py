from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from app.core.config import settings
import redis.asyncio as redis
from typing import Any

router = APIRouter()


@router.get("")
async def health_check() -> dict[str, str]:
    return {"status": "healthy", "app": settings.APP_NAME}


@router.get("/detailed")
async def detailed_health(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    health_status = {
        "status": "healthy",
        "app": settings.APP_NAME,
        "database": "unknown",
        "redis": "unknown",
    }

    try:
        await db.execute(text("SELECT 1"))
        health_status["database"] = "connected"
    except Exception:
        health_status["database"] = "disconnected"
        health_status["status"] = "degraded"

    try:
        redis_client = redis.from_url(settings.REDIS_URL)
        is_connected = await redis_client.ping()
        health_status["redis"] = "connected" if is_connected else "disconnected"
        await redis_client.aclose()
    except Exception:
        health_status["redis"] = "disconnected"
        health_status["status"] = "degraded"

    return health_status


@router.get("/ready")
async def readiness_probe() -> dict[str, str]:
    return {"status": "ready"}


@router.get("/live")
async def liveness_probe() -> dict[str, str]:
    return {"status": "alive"}
