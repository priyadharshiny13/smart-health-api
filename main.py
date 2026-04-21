from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from loguru import logger

from app.core.config import settings
from app.api.v1 import api_router

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## Smart Health API Platform

A production-grade REST API for health record management with AI-powered oral cancer risk prediction.

### Features
- 🔐 **JWT Authentication** with role-based access (Patient / Doctor / Admin)
- 📋 **Health Records** — full CRUD with MySQL
- 🧠 **CNN Prediction** — upload lip/tongue images, get cancer risk analysis
- ⚙️ **Async Reports** — background task processing via Celery + Redis
- 🐳 **Dockerized** — consistent dev & production environments
- 🚀 **AWS EC2 Ready** — with GitHub Actions CI/CD

### Tech Stack
FastAPI · MySQL · SQLAlchemy · Celery · Redis · Docker · TensorFlow · AWS EC2
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# State
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


# Routers
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Health Check"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health Check"])
def health():
    return {"status": "ok"}
