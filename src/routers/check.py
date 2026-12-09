"""Router de checks de crédito/solvencia y notas internas."""

from fastapi import APIRouter, HTTPException

from src.models import Check, CheckRequest, InternalNote, InternalNoteIn
from src.services.check_service import (
    add_internal_note,
    get_saved_check,
    list_internal_notes,
    run_check,
)

router = APIRouter(prefix="/api/check", tags=["check"])


@router.post("", response_model=Check)
def create_check(body: CheckRequest) -> Check:
    try:
        return run_check(body.rut, body.name)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/{rut}", response_model=Check)
def get_check(rut: str) -> Check:
    try:
        saved = get_saved_check(rut)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if saved is None:
        raise HTTPException(status_code=404, detail="Check no encontrado para ese RUT")
    return saved


@router.post("/notes", response_model=InternalNote)
def create_note(body: InternalNoteIn) -> InternalNote:
    try:
        return add_internal_note(body)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/{rut}/notes", response_model=list[InternalNote])
def get_notes(rut: str) -> list[InternalNote]:
    try:
        return list_internal_notes(rut)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
