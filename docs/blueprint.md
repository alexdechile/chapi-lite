# Esquema de datos — chapi-lite (MVP)

## Entidades

### Persona
- `rut` (PK)
- `nombres`
- `estado_civil`
- `nacionalidad`

### Empresa
- `rut` (PK)
- `razon_social`
- `socios[]` → ref Persona
- `representantes[]` → ref Persona

### Check
- `id` (PK)
- `rut`
- `score.value` (float)
- `score.label` (`low` | `medium` | `high`)
- `fuentes[]` (nombre, fecha_consulta)
- `created_at`
- `pdf_report_url`

### Vínculo
- `id` (PK)
- `persona_rut` / `empresa_rut`
- `tipo` (`socio` | `cónyuge` | `pariente` | `director`)
- `origen` (fuente que lo detectó)

### Alerta
- `id` (PK)
- `check_id` / `vínculo_id`
- `nivel` (`info` | `warn` | `critical`)
- `status` (`nueva` | `revisada` | `cerrada`)

### Decisión
- `id` (PK)
- `caso_id`
- `decision` (`aprobar` | `rechazar` | `escalar`)
- `evidencia[]`
- `user`
- `created_at`

## Fuentes (MVP)

Públicas: SII · Poder Judicial · Diario Oficial · ONUM/OFAC · PEP.
De pago (fase 2): Equifax/Dicom · Sinacofi · LexisNexis.