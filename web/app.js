let currentRut = null;

const SOURCE_LABELS = {
  historial_interno: "Historial interno Comerza",
  boletin_concursal_index: "Boletín Concursal (SUPERIR)",
  pjud_ojv: "Poder Judicial (OJV)",
  boletin_concursal_web: "Buscador web SUPERIR",
  sii_situacion_tributaria: "Situación Tributaria (SII)",
};

const STATUS_LABELS = {
  ok: "Verificado",
  manual: "Manual",
  no_disponible: "Sin índice",
  error: "Error",
};

const SCORE_LABELS = {
  low: "Riesgo bajo",
  medium: "Riesgo medio",
  high: "Riesgo alto",
  unknown: "Sin datos",
};

const NOTE_LABELS = {
  pago_ok: "Pago OK",
  atraso: "Atraso",
  cheque_protestado: "Cheque protestado",
  nota: "Nota",
};

async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401) {
    showAuthGate(data.login_url || "https://clau.comerza.cl");
    throw new Error("No autenticado");
  }
  if (!res.ok) {
    throw new Error(data.detail || `Error HTTP ${res.status}`);
  }
  return data;
}

function showAuthGate(loginUrl) {
  document.getElementById("auth-gate").classList.remove("hidden");
  document.getElementById("app-content").classList.add("hidden");
  document.getElementById("login-link").href = loginUrl;
}

function setError(msg) {
  const el = document.getElementById("form-error");
  if (!msg) {
    el.classList.add("hidden");
    el.textContent = "";
  } else {
    el.textContent = msg;
    el.classList.remove("hidden");
  }
}

function renderCheck(check) {
  currentRut = check.rut;
  document.getElementById("result-card").classList.remove("hidden");
  document.getElementById("res-name").textContent = `${check.name} · ${check.rut}`;
  document.getElementById("res-meta").textContent =
    `Ficha #${check.id} · Evaluado por ${check.created_by} · ${new Date(check.created_at).toLocaleString("es-CL")}`;

  const pct = Math.round((check.score.value || 0) * 100);
  const labelText = SCORE_LABELS[check.score.label] || check.score.label;
  const badge = document.getElementById("res-badge");
  badge.className = `badge ${check.score.label}`;
  badge.textContent = check.score.label === "unknown" ? labelText : `${labelText} · ${pct}%`;

  const barFill = document.getElementById("res-bar-fill");
  barFill.className = `risk-bar-fill ${check.score.label}`;
  barFill.style.width = `${Math.max(pct, check.score.label === "low" ? 8 : 0)}%`;

  const concCount = check.data.procedimientos_concursales_count || 0;
  const alertCount = check.data.alertas_internas_count || 0;
  const notesCount = check.data.notas_internas_count || 0;

  const metrics = document.getElementById("res-metrics");
  metrics.innerHTML = "";
  const kpis = [
    { label: "Quiebras / Concursales", value: concCount, tone: concCount > 0 ? "danger" : "ok" },
    { label: "Alertas internas de pago", value: alertCount, tone: alertCount > 0 ? "warn" : "ok" },
    { label: "Registros en bitácora", value: notesCount, tone: "" },
  ];
  for (const k of kpis) {
    const box = document.createElement("div");
    box.className = `metric-box ${k.tone}`.trim();
    const lbl = document.createElement("span");
    lbl.className = "metric-label";
    lbl.textContent = k.label;
    const val = document.createElement("strong");
    val.textContent = String(k.value);
    box.appendChild(lbl);
    box.appendChild(val);
    metrics.appendChild(box);
  }

  const concBlock = document.getElementById("res-concursales");
  const concTbody = document.getElementById("res-concursales-list");
  concTbody.innerHTML = "";
  if (check.data.concursales && check.data.concursales.length > 0) {
    concBlock.classList.remove("hidden");
    for (const c of check.data.concursales) {
      const tr = document.createElement("tr");
      for (const cellText of [
        c.tipo_procedimiento || "—",
        c.rol || "—",
        c.tribunal || "—",
        c.fecha_publicacion || "—",
      ]) {
        const td = document.createElement("td");
        td.textContent = cellText;
        tr.appendChild(td);
      }
      concTbody.appendChild(tr);
    }
  } else {
    concBlock.classList.add("hidden");
  }

  const srcGrid = document.getElementById("res-sources");
  srcGrid.innerHTML = "";
  for (const f of check.fuentes || []) {
    const tile = document.createElement("div");
    tile.className = "source-tile";

    const top = document.createElement("div");
    top.className = "source-top";

    const title = document.createElement("span");
    title.className = "source-title";
    title.textContent = SOURCE_LABELS[f.nombre] || f.nombre;

    const pill = document.createElement("span");
    pill.className = `status-pill ${f.status}`;
    pill.textContent = STATUS_LABELS[f.status] || f.status;

    top.appendChild(title);
    top.appendChild(pill);
    tile.appendChild(top);

    const detail = document.createElement("div");
    detail.className = "source-detail";
    detail.textContent = f.detail;
    tile.appendChild(detail);

    if (f.url_manual) {
      const a = document.createElement("a");
      a.className = "source-link";
      a.href = f.url_manual;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "Abrir portal ↗";
      tile.appendChild(a);
    }

    srcGrid.appendChild(tile);
  }

  loadNotes(check.rut);
}

async function loadNotes(rut) {
  const ul = document.getElementById("res-notes");
  ul.innerHTML = "<li class='muted'>Cargando bitácora...</li>";
  try {
    const res = await apiFetch(`/api/check/notes?rut=${encodeURIComponent(rut)}`);
    ul.innerHTML = "";
    if (!res.notes.length) {
      ul.innerHTML = "<li class='muted'>Sin notas internas registradas para este RUT.</li>";
      return;
    }
    for (const n of res.notes) {
      const li = document.createElement("li");
      li.className = "note-item";

      const main = document.createElement("div");
      main.className = "note-main";

      const tag = document.createElement("span");
      tag.className = `note-tag ${n.tipo}`;
      tag.textContent = NOTE_LABELS[n.tipo] || n.tipo;
      main.appendChild(tag);

      if (n.monto != null) {
        const amt = document.createElement("span");
        amt.className = "note-amount";
        amt.textContent = `$${Number(n.monto).toLocaleString("es-CL")}`;
        main.appendChild(amt);
      }

      const txt = document.createElement("span");
      txt.textContent = n.detalle;
      main.appendChild(txt);

      const meta = document.createElement("span");
      meta.className = "note-meta";
      meta.textContent = `${n.created_by} · ${new Date(n.created_at).toLocaleDateString("es-CL")}`;

      li.appendChild(main);
      li.appendChild(meta);
      ul.appendChild(li);
    }
  } catch (err) {
    ul.innerHTML = `<li class="error">${err.message}</li>`;
  }
}

async function loadRecent() {
  const ul = document.getElementById("recent-list");
  try {
    const res = await apiFetch("/api/check");
    ul.innerHTML = "";
    if (!res.items.length) {
      ul.innerHTML = "<li class='muted'>Aún no hay evaluaciones guardadas.</li>";
      return;
    }
    for (const item of res.items) {
      const li = document.createElement("li");
      li.className = "recent-item";

      const info = document.createElement("div");
      info.className = "recent-info";
      const strong = document.createElement("strong");
      strong.textContent = item.name;
      const small = document.createElement("small");
      small.textContent = `${item.rut} · ${new Date(item.created_at).toLocaleDateString("es-CL")}`;
      info.appendChild(strong);
      info.appendChild(small);

      const dot = document.createElement("span");
      dot.className = `dot ${item.score_label}`;
      dot.title = SCORE_LABELS[item.score_label] || item.score_label;

      li.appendChild(info);
      li.appendChild(dot);

      li.addEventListener("click", async () => {
        try {
          const full = await apiFetch(`/api/check/${encodeURIComponent(item.rut)}`);
          renderCheck(full);
        } catch (err) {
          setError(err.message);
        }
      });
      ul.appendChild(li);
    }
  } catch {
    // Handled by apiFetch
  }
}

async function init() {
  try {
    const { user } = await apiFetch("/api/me");
    document.getElementById("user-bar").textContent = `${user.email} (${user.role})`;
    document.getElementById("app-content").classList.remove("hidden");
    loadRecent();
  } catch {
    // Auth gate already shown
  }

  document.getElementById("check-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    setError("");
    const rut = document.getElementById("rut-input").value;
    const name = document.getElementById("name-input").value;
    try {
      const check = await apiFetch("/api/check", {
        method: "POST",
        body: JSON.stringify({ rut, name }),
      });
      renderCheck(check);
      loadRecent();
    } catch (err) {
      setError(err.message);
    }
  });

  document.getElementById("btn-lookup").addEventListener("click", async () => {
    setError("");
    const rut = document.getElementById("rut-input").value;
    if (!rut.trim()) {
      setError("Ingresa un RUT para consultar");
      return;
    }
    try {
      const check = await apiFetch(`/api/check/${encodeURIComponent(rut)}`);
      renderCheck(check);
    } catch (err) {
      setError(err.message);
    }
  });

  document.getElementById("note-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!currentRut) return;
    setError("");
    const tipo = document.getElementById("note-tipo").value;
    const montoRaw = document.getElementById("note-monto").value;
    const detalle = document.getElementById("note-detalle").value;
    try {
      await apiFetch("/api/check/notes", {
        method: "POST",
        body: JSON.stringify({
          rut: currentRut,
          tipo,
          detalle,
          monto: montoRaw === "" ? null : Number(montoRaw),
        }),
      });
      document.getElementById("note-detalle").value = "";
      document.getElementById("note-monto").value = "";
      loadNotes(currentRut);
    } catch (err) {
      setError(err.message);
    }
  });

  document.getElementById("btn-print").addEventListener("click", () => window.print());
}

init();
