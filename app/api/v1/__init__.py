from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, health_records, predict, reports

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(health_records.router)
api_router.include_router(predict.router)
api_router.include_router(reports.router)
