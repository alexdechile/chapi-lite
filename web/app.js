let currentRut = null;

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
  document.getElementById("res-name").textContent = `${check.name} (${check.rut})`;
  document.getElementById("res-meta").textContent =
    `ID ${check.id} · Evaluado por ${check.created_by} · ${new Date(check.created_at).toLocaleString("es-CL")}`;

  const badge = document.getElementById("res-badge");
  badge.className = `badge ${check.score.label}`;
  badge.textContent = `${check.score.label} (${check.score.value})`;

  const metrics = document.getElementById("res-metrics");
  metrics.innerHTML = `
    <div class="metric-box"><span class="muted">Quiebras / Concursales</span><strong>${check.data.procedimientos_concursales_count}</strong></div>
    <div class="metric-box"><span class="muted">Alertas internas</span><strong>${check.data.alertas_internas_count}</strong></div>
    <div class="metric-box"><span class="muted">Notas totales</span><strong>${check.data.notas_internas_count}</strong></div>
  `;

  const concBlock = document.getElementById("res-concursales");
  const concList = document.getElementById("res-concursales-list");
  concList.innerHTML = "";
  if (check.data.concursales && check.data.concursales.length > 0) {
    concBlock.classList.remove("hidden");
    for (const c of check.data.concursales) {
      const li = document.createElement("li");
      li.textContent = `${c.tipo_procedimiento} · Rol ${c.rol || "N/D"} · ${c.tribunal || ""} (${c.fecha_publicacion || ""})`;
      concList.appendChild(li);
    }
  } else {
    concBlock.classList.add("hidden");
  }

  const srcList = document.getElementById("res-sources");
  srcList.innerHTML = "";
  for (const f of check.fuentes || []) {
    const li = document.createElement("li");
    const strong = document.createElement("strong");
    strong.textContent = f.nombre;
    li.appendChild(strong);
    li.appendChild(document.createTextNode(` [${f.status}]: ${f.detail}`));
    if (f.url_manual) {
      li.appendChild(document.createTextNode(" — "));
      const a = document.createElement("a");
      a.href = f.url_manual;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "Abrir portal";
      li.appendChild(a);
    }
    srcList.appendChild(li);
  }

  loadNotes(check.rut);
}

async function loadNotes(rut) {
  const ul = document.getElementById("res-notes");
  ul.innerHTML = "<li class='muted'>Cargando notas...</li>";
  try {
    const res = await apiFetch(`/api/check/notes?rut=${encodeURIComponent(rut)}`);
    ul.innerHTML = "";
    if (!res.notes.length) {
      ul.innerHTML = "<li class='muted'>Sin notas internas registradas para este RUT.</li>";
      return;
    }
    for (const n of res.notes) {
      const li = document.createElement("li");
      const monto = n.monto != null ? ` · $${Number(n.monto).toLocaleString("es-CL")}` : "";
      li.textContent = `[${n.tipo}]${monto} ${n.detalle} — ${n.created_by} (${new Date(n.created_at).toLocaleDateString("es-CL")})`;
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
      const strong = document.createElement("strong");
      strong.textContent = item.name;
      const badge = document.createElement("span");
      badge.className = `badge ${item.score_label}`;
      badge.textContent = item.score_label;
      const dateSpan = document.createElement("span");
      dateSpan.className = "muted";
      dateSpan.textContent = new Date(item.created_at).toLocaleString("es-CL");

      li.appendChild(strong);
      li.appendChild(document.createTextNode(` (${item.rut}) · `));
      li.appendChild(badge);
      li.appendChild(document.createTextNode(" · "));
      li.appendChild(dateSpan);
      li.style.cursor = "pointer";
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
