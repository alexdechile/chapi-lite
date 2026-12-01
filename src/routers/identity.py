"""Endpoints de identidad: nombre <-> RUT (MVP)."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.services.store import store

router = APIRouter(prefix="/api", tags=["identity"])


class NameToRutIn(BaseModel):
    name: str
    page: int = 1
    size: int = 20


class RutToNameIn(BaseModel):
    rut: str


@router.post("/name-to-rut")
def name_to_rut(body: NameToRutIn):
    resultado = store.name_to_rut(body.name, body.page, body.size)
    if resultado["total"] == 0:
        return {**resultado}
    return resultado


@router.post("/rut-to-name")
def rut_to_name(body: RutToNameIn):
    nombre = store.rut_to_name(body.rut)
    if nombre is None:
        raise HTTPException(status_code=404, detail="RUT no encontrado")
    return {"rut": body.rut, "name": nombre}
