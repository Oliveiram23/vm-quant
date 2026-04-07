from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import structlog

from src.config import settings
from src.api.routes import gex, health
from src.db.database import init_db

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting VM Quant API...")
    await init_db()
    yield
    # Shutdown
    logger.info("Shutting down VM Quant API...")


app = FastAPI(
    title=settings.APP_NAME,
    description="Gamma Exposure Dashboard API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(health.router, tags=["Health"])
app.include_router(gex.router, prefix="/api/v1/gex", tags=["GEX"])


@app.get("/")
async def root():
    return {"message": "VM Quant GEX API", "docs": "/docs"}
