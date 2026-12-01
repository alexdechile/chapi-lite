"""Router de checks (KYC/KYB MVP)."""

from fastapi import APIRouter

from src.models import Check, CheckData, Score
from src.services.check_service import run_check

router = APIRouter(prefix="/api/check", tags=["check"])


@router.post("")
async def create_check(rut: str, name: str) -> Check:
    return run_check(rut, name)


@router.get("/{rut}")
async def get_check(rut: str) -> Check:
    return run_check(rut, "Consulta " + rut)
