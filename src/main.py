"""Entry point FastAPI para chapi-lite MVP."""

from fastapi import FastAPI

from src.routers.check import router as check_router
from src.routers.identity import router as identity_router

app = FastAPI(title="chapi-lite")


@app.get("/health")
async def health():
    return {"status": "ok"}


app.include_router(check_router)
app.include_router(identity_router)
