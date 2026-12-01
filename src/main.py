"""Entry point FastAPI para chapi-lite MVP."""

from fastapi import FastAPI

from src.routers.check import router

app = FastAPI(title="chapi-lite")


@app.get("/health")
async def health():
    return {"status": "ok"}


app.include_router(router)
