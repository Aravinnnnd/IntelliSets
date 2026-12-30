from fastapi import APIRouter
from app.api.routes.health import router as health_router
from app.api.routes.physiology import router as physiology_router
from app.api.routes.equipment import router as equipment_router
from app.api.routes.posture import router as posture_router
from app.api.routes.coaching import router as coaching_router


api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(physiology_router)
api_router.include_router(equipment_router)
api_router.include_router(posture_router)
api_router.include_router(coaching_router)
