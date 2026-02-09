from fastapi import APIRouter
from app.api.v1.endpoints import reward

api_router = APIRouter()
api_router.include_router(reward.router, prefix="/reward", tags=["reward"])
