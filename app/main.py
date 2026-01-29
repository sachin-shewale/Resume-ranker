from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logger import setup_logging, get_logger
from app.core.database import init_db
from app.api.v1.api import api_router
from app.api.routes import APITags

# Initialize logging
setup_logging(
    log_level=settings.LOG_LEVEL,
    log_file=settings.LOG_FILE,
    json_format=settings.LOG_JSON_FORMAT
)

logger = get_logger(__name__)


def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="AI-powered resume ranking system",
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_tags=APITags.get_all_tags(),
    )
    
    # Set up CORS
    if settings.BACKEND_CORS_ORIGINS:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    # Include API router
    application.include_router(api_router, prefix=settings.API_V1_STR)
    
    # Initialize database
    @application.on_event("startup")
    async def startup_event():
        """Initialize database on application startup."""
        init_db()
        logger.info("Database initialized successfully")
    
    logger.info(
        f"Application initialized",
        extra={
            "environment": settings.ENVIRONMENT.value,
            "version": settings.VERSION
        }
    )
    
    return application


app = create_application()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8002,
        reload=settings.DEBUG,
    )


