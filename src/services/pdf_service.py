"""Generación de ficha PDF interna de crédito y solvencia (reportlab)."""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from src.models import Check
from src.utils.rut import sanitize_filename_part

REPORTS_DIR = Path("data") / "reports"


def generate_check_pdf(check: Check, out_dir: Path | None = None) -> str:
    out = (out_dir or REPORTS_DIR).resolve()
    out.mkdir(parents=True, exist_ok=True)

    safe_rut = sanitize_filename_part(check.rut)
    safe_id = sanitize_filename_part(check.id)
    filename = f"check_{safe_rut}_{safe_id}.pdf"
    path = (out / filename).resolve()
    if out not in path.parents:
        raise ValueError("Ruta de salida de PDF inválida")

    c = canvas.Canvas(str(path), pagesize=A4)
    _, h = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(20 * mm, h - 20 * mm, "chapi-lite — Ficha interna de solvencia")
    c.setFont("Helvetica", 11)

    y = h - 34 * mm
    c.drawString(20 * mm, y, f"RUT: {check.rut}")
    c.drawString(20 * mm, y - 6 * mm, f"Nombre / Razón social: {check.name}")
    c.drawString(20 * mm, y - 12 * mm, f"Score: {check.score.value} ({check.score.label})")
    c.drawString(20 * mm, y - 18 * mm, f"Generado (UTC): {check.created_at.isoformat()}")

    y -= 32 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "Indicadores de crédito y solvencia:")
    c.setFont("Helvetica", 10)
    items = [
        ("Procedimientos concursales (quiebra/reorg.)", check.data.procedimientos_concursales_count),
        ("Alertas internas de pago", check.data.alertas_internas_count),
        ("Causas civiles", check.data.causas_civiles_count),
        ("Causas laborales", check.data.causas_laborales_count),
        ("Multas laborales", check.data.multas_laborales_count),
        ("Causas penales", check.data.causas_penales_count),
    ]
    if check.data.sii_inicio_actividades:
        items.append(("SII inicio actividades", check.data.sii_inicio_actividades))
    if check.data.sii_rubro:
        items.append(("SII rubro", check.data.sii_rubro))
    if check.data.sii_tramo_ventas:
        items.append(("SII tramo ventas", check.data.sii_tramo_ventas))

    for label, valor in items:
        y -= 6 * mm
        c.drawString(20 * mm, y, f"- {label}: {valor}")

    if check.fuentes:
        y -= 12 * mm
        c.setFont("Helvetica-Bold", 11)
        c.drawString(20 * mm, y, "Estado de fuentes consultadas:")
        c.setFont("Helvetica", 9)
        for f in check.fuentes:
            y -= 5.5 * mm
            line = f"- {f.nombre} [{f.status}]: {f.detail}"
            c.drawString(20 * mm, y, line[:105])
            if f.url_manual:
                y -= 4.5 * mm
                c.drawString(24 * mm, y, f"Link manual: {f.url_manual}")

    c.save()
    return str(path)
