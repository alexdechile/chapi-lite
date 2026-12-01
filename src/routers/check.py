"""Router de checks (KYC/KYB MVP)."""

from fastapi import APIRouter
from datetime import datetime

from src.models import Check
from src.services.check_service import run_check

router = APIRouter(prefix="/api/check", tags=["check"])


@router.post("")
async def create_check(rut: str, name: str):
    data = run_check(rut, name)
    return Check(**data)


@router.get("/{rut}")
async def get_check(rut: str):
    return {"rut": rut, "stub": True}
