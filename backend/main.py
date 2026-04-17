from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.devices import router as device_router
from api.routes.energy import router as energy_router
from core.logging_setup import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("HomeSync API starting up")
    yield

app = FastAPI(
    title="HomeSync API",
    description="Smart home integration backend for HomeSync",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(device_router)
app.include_router(energy_router)


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "homesync-api"}
