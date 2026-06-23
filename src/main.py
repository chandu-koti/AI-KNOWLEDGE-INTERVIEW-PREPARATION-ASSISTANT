import uvicorn
from fastapi import FastAPI
from src.core.config import settings
from src.core.logging import setup_logging, logger
from src.db.database import engine, Base
from src.api.routes import router

# Configure logging
setup_logging()

# Create database tables automatically
logger.info("Initializing database tables...")
Base.metadata.create_all(bind=engine)

# Initialize FastAPI App
app = FastAPI(
    title=settings.APP_NAME,
    description="Backend foundation architecture for managing AI interview prep workflows.",
    version="1.0.0"
)

# Attach API Router
app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Welcome to AI Interview Preparation Assistant Foundation API"}

if __name__ == "__main__":
    logger.info(f"Starting {settings.APP_NAME} in {settings.APP_ENV} mode...")
    uvicorn.run(
        "src.main.py:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True if settings.APP_ENV == "development" else False
    )
