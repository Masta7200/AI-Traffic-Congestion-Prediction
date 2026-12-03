"""FastAPI entry point.

Run from the backend/ folder:
    uvicorn app.main:app --reload
Docs: http://localhost:8000/docs
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import get_settings
from app.services.analytics_service import get_analytics_service
from app.services.forecast_service import get_forecast_service
from app.services.prediction_service import get_prediction_service

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s: %(message)s")
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Load model and dataset once at startup instead of on the first request.
    get_prediction_service()
    get_analytics_service()
    get_forecast_service()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Classifies the current traffic situation (low / normal / high / heavy) and forecasts it 15, 30 and 60 minutes ahead.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix=settings.api_prefix)


@app.get("/", include_in_schema=False)
def root():
    return {"message": settings.app_name, "docs": "/docs"}
