from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.api.routes.departments import router as departments_router
from app.core.db import dispose_engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Startup: nothing required (engine is lazy)
    yield
    # Shutdown: ensure DB connections are closed
    await dispose_engine()


app = FastAPI(title="Org Structure API", lifespan=lifespan)
app.include_router(departments_router)

@app.get("/health")
async def health():
    return {"status": "ok"}