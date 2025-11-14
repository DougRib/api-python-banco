from __future__ import annotations

from fastapi import FastAPI

from .config import settings
from .database import init_db
from .routers import auth as auth_router
from .routers import transactions as transactions_router

app = FastAPI(title=settings.app_name)


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth_router.router)
app.include_router(transactions_router.router)
