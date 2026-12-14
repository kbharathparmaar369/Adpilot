from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import health
from app.core.config import settings

app = FastAPI(
    title="AdPilot API",
    description="Advertising intelligence and campaign optimization platform.",
    version="0.1.0",
)

# CORS lets the browser app on localhost:5173 call this API on localhost:8000.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/v1")