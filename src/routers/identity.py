"""Endpoints de identidad: nombre <-> RUT."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.services.store import store
from src.utils.rut import validate_rut

router = APIRouter(prefix="/api", tags=["identity"])


class NameToRutIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)


class RutToNameIn(BaseModel):
    rut: str = Field(..., min_length=3, max_length=20)


@router.post("/name-to-rut")
def name_to_rut(body: NameToRutIn):
    return store.name_to_rut(body.name, body.page, body.size)


@router.post("/rut-to-name")
def rut_to_name(body: RutToNameIn):
    try:
        norm_rut = validate_rut(body.rut)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    nombre = store.rut_to_name(norm_rut)
    if nombre is None:
        raise HTTPException(status_code=404, detail="RUT no encontrado")
    return {"rut": norm_rut, "name": nombre}
