"""Generación de reporte PDF por check (MVP, reportlab)."""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from src.models import Check

REPORTS_DIR = Path("data") / "reports"


def generate_check_pdf(check: Check, out_dir: Path | None = None) -> str:
    out = out_dir or REPORTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    filename = f"check_{check.rut}_{check.id}.pdf"
    path = out / filename

    c = canvas.Canvas(str(path), pagesize=A4)
    w, h = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(20 * mm, h - 20 * mm, "chapi-lite")
    c.setFont("Helvetica-Bold", 13)
    c.drawString(20 * mm, h - 32 * mm, "Reporte de check KYC/KYB")

    c.setFont("Helvetica", 11)
    y = h - 48 * mm
    c.drawString(20 * mm, y, f"RUT: {check.rut}")
    c.drawString(20 * mm, y - 6 * mm, f"Nombre: {check.name}")
    c.drawString(20 * mm, y - 12 * mm, f"Score: {check.score.value} ({check.score.label})")
    c.drawString(20 * mm, y - 18 * mm, f"Generado: {check.created_at}")

    y -= 40 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "Antecedentes:")
    c.setFont("Helvetica", 10)
    items = [
        ("Causas penales (RUT)", check.data.causas_penales_rut_match_count),
        ("Causas penales (nombre)", check.data.causas_penales_name_match_count),
        ("Causas civiles", check.data.causas_civiles_count),
        ("Causas laborales", check.data.causas_laborales_count),
        ("Causas sindicales", check.data.causas_sindicales_count),
        ("Sanciones internacionales", check.data.international_sanctions_count),
        ("PEP", "Sí" if check.data.pep else "No"),
    ]
    for label, valor in items:
        y -= 7 * mm
        c.drawString(20 * mm, y, f"- {label}: {valor}")

    c.save()
    return str(path)
