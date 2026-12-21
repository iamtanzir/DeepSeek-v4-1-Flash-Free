"use strict";

/* ============================================================
   Tanzir AI Studio — front end
   Talks only to the studio's own loopback server, and only with
   the per-run token the server injected into this page.
   ============================================================ */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const TOKEN = (document.querySelector('meta[name="studio-token"]') || {}).content || "";
const TOKEN_READY = Boolean(TOKEN) && TOKEN !== "__STUDIO_TOKEN__";
const GB = 1024 ** 3;

const FIT_LABEL = {
  fits: "Fits",
  ssd: "SSD path",
  "too-large": "Too large",
  unset: "—",
};

const state = {
  machine: null,
  catalog: [],
  quick: [],
  jobs: [],
  repo: null,
  query: "",
  fitOnly: false,
  fileSort: "size",
  poll: 0,
  inspecting: false,
  settings: null,
  skills: [],
  chats: [],
  chat: null,
  proposals: [],
  sending: false,
  streamAbort: null,
  testModels: [],
  connLive: null,
  attachment: null,
  image: null,
};

/* ----------------------------- utilities ----------------------------- */

function fmtBytes(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  if (value < 1000) return `${value} B`;
  const kb = value / 1024;
  if (kb < 1000) return `${kb < 10 ? kb.toFixed(1) : Math.round(kb)} KB`;
  const mb = value / 1024 ** 2;
  if (mb < 1000) return `${mb < 10 ? mb.toFixed(1) : Math.round(mb)} MB`;
  const gb = value / GB;
  return `${gb >= 100 ? Math.round(gb) : gb.toFixed(1)} GB`;
}

function fmtCount(value) {
  if (value === null || value === undefined) return "—";
  return new Intl.NumberFormat("en-US").format(value);
}

function fmtDate(iso) {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return date.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

async function api(path, { method = "GET", body } = {}) {
  if (!TOKEN_READY) {
    throw new Error("Open the studio with `python app.py` — this copy has no session token.");
  }
  const res = await fetch(path, {
    method,
    cache: "no-store",
    headers: {
      "X-Studio-Token": TOKEN,
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `The studio answered HTTP ${res.status}.`);
  return data;
}

function toast(message, tone = "") {
  const box = $("#toasts");
  if (!box) return;
  const el = document.createElement("p");
  el.className = "toast";
  if (tone) el.dataset.tone = tone;
  el.textContent = message;
  box.append(el);
  setTimeout(() => el.remove(), 4600);
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const holder = document.createElement("textarea");
    holder.value = text;
    holder.setAttribute("readonly", "");
    holder.style.position = "fixed";
    holder.style.top = "-1000px";
    document.body.append(holder);
    holder.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch {
      ok = false;
    }
    holder.remove();
    return ok;
  }
}

function setStat(id, big, small) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = "";
  el.append(document.createTextNode(big));
  if (small) {
    const note = document.createElement("small");
    note.textContent = ` ${small}`;
    el.append(note);
  }
}

function fitBadge(fit) {
  const span = document.createElement("span");
  span.className = "fit";
  span.dataset.fit = fit;
  const bar = document.createElement("span");
  bar.className = "bar";
  bar.setAttribute("aria-hidden", "true");
  span.append(bar, document.createTextNode(FIT_LABEL[fit] || "—"));
  return span;
}

function button(label, className, onClick) {
  const el = document.createElement("button");
  el.type = "button";
  el.className = className;
  el.textContent = label;
  el.addEventListener("click", onClick);
  return el;
}

/* ------------------------------- fit -------------------------------- */

function fitFor(model) {
  if (!state.machine) return "unset";
  const ram = state.machine.ram_total_gb || 0;
  if (ram >= model.floor_gb) return "fits";
  if (String(model.floor_text || "").toLowerCase().includes("ssd")) return "ssd";
  return "too-large";
}

/* ----------------------------- machine ------------------------------ */

function renderMachine() {
  const m = state.machine;
  if (!m) return;

  setStat("stat-ram", `${m.ram_total_gb} GB`, "installed");
  $("#stat-ram-note").textContent = `${m.ram_free_gb} GB free right now`;

  setStat("stat-disk", fmtBytes(m.disk_free_gb * GB), "free");
  $("#stat-disk-note").textContent = `of ${fmtBytes(m.disk_total_gb * GB)} at the model folder`;

  setStat("stat-cpu", m.cpu || "Unknown CPU");
  $("#stat-cpu-note").textContent = `${m.cores} logical cores · ${m.arch}`;

  setStat("stat-os", m.os || "Unknown system");
  $("#stat-os-note").textContent = `Python ${m.python}`;

  const path = $("#models-path");
  path.value = m.models_dir;
  path.title = m.models_dir;

  renderVerdict();
  renderOllama();
}

function renderVerdict() {
  const el = $("#fit-verdict");
  if (!el) return;
  if (!state.machine || !state.catalog.length) {
    el.textContent = "Measuring this machine…";
    return;
  }

  const ram = state.machine.ram_total_gb;
  const freeDisk = state.machine.disk_free_gb;
  const fit = state.catalog.filter((model) => fitFor(model) === "fits");
  const best = fit.sort((a, b) => b.floor_gb - a.floor_gb)[0];
  const text = document.createElement("span");

  if (best) {
    text.append(
      document.createTextNode(
        `${ram} GB installed: ${best.label} is the largest resident model here, at ${best.floor_text}. `
      )
    );
    const strong = document.createElement("strong");
    strong.textContent = `${fit.length} of ${state.catalog.length}`;
    text.append(strong, document.createTextNode(" catalog entries fit without offload."));
  } else {
    text.append(
      document.createTextNode(
        `${ram} GB installed: nothing in the catalog fits resident. The SSD-offload path or a smaller model is the honest next step.`
      )
    );
  }

  const disk = document.createElement("span");
  disk.className = "stat-n";
  disk.textContent = ` ${fmtBytes(freeDisk * GB)} free for weights.`;
  text.append(disk);

  el.textContent = "";
  el.append(text);
}

function renderOllama() {
  const rows = $("#ollama-rows");
  const wrap = $("#ollama-wrap");
  const note = $("#ollama-note");
  if (!rows || !wrap || !note) return;

  const models = (state.machine && state.machine.ollama) || [];
  rows.textContent = "";

  if (!models.length) {
    wrap.hidden = true;
    note.textContent = "Nothing answering on 11434, or no models pulled yet.";
    return;
  }

  let total = 0;
  for (const item of models) {
    total += item.size || 0;
    const tr = document.createElement("tr");
    const th = document.createElement("th");
    th.scope = "row";
    th.className = "mono";
    th.textContent = item.name || "—";
    const size = document.createElement("td");
    size.className = "num mono";
    size.dataset.label = "Size on disk";
    size.textContent = fmtBytes(item.size);
    const modified = document.createElement("td");
    modified.dataset.label = "Modified";
    modified.textContent = fmtDate(item.modified);
    tr.append(th, size, modified);
    rows.append(tr);
  }

  wrap.hidden = false;
  note.textContent = `${models.length} model${models.length === 1 ? "" : "s"} · ${fmtBytes(total)} on disk`;
}

/* ------------------------------ models ------------------------------ */

function renderModels() {
  const tbody = $("#model-rows");
  if (!tbody) return;
  tbody.textContent = "";

  const query = state.query.trim().toLowerCase();
  let shown = 0;
  let hidden = 0;

  for (const model of state.catalog) {
    const fit = fitFor(model);
    const haystack = `${model.label} ${model.id} ${model.shape} ${model.use}`.toLowerCase();
    const matches = !query || haystack.includes(query);
    const fits = fit === "fits" || fit === "ssd";

    if (!matches || (state.fitOnly && !fits)) {
      hidden += 1;
      continue;
    }

    const tr = document.createElement("tr");
    tr.dataset.fit = fit;

    const th = document.createElement("th");
    th.scope = "row";
    const wrap = document.createElement("div");
    wrap.className = "model-name";
    const name = document.createElement("span");
    name.className = "id";
    name.textContent = model.label;
    const meta = document.createElement("span");
    meta.className = "task";
    meta.textContent = `${model.id} · ${model.use}`;
    wrap.append(name, meta);
    th.append(wrap);

    const shape = document.createElement("td");
    shape.dataset.label = "Shape";
    shape.textContent = model.shape;

    const floor = document.createElement("td");
    floor.className = "num";
    floor.dataset.label = "Memory floor";
    floor.textContent = model.floor_text;

    const fitCell = document.createElement("td");
    fitCell.dataset.label = "Fit";
    fitCell.append(fitBadge(fit));

    const action = document.createElement("td");
    action.className = "cell-action";
    if (model.source && model.source.kind === "hf") {
      action.append(
        button("Get", "btn btn-ghost", () => {
          openRepo(model.source.repo);
        })
      );
    } else if (model.source && model.source.kind === "ollama") {
      action.append(
        button("Copy pull", "btn btn-ghost", async () => {
          const cmd = `ollama pull ${model.source.tag}`;
          const ok = await copyText(cmd);
          toast(ok ? `Copied: ${cmd}` : cmd, ok ? "good" : "bad");
        })
      );
    } else {
      const note = document.createElement("span");
      note.className = "mono";
      note.style.color = "var(--text-3)";
      note.textContent = "project script";
      note.title = model.source ? model.source.label : "local";
      action.append(note);
    }

    tr.append(th, shape, floor, fitCell, action);
    tbody.append(tr);
    shown += 1;
  }

  const count = $("#model-count");
  if (count) {
    const total = state.catalog.length;
    count.textContent = total
      ? `${shown} of ${total} shown${hidden ? ` · ${hidden} filtered` : ""}`
      : "Catalog did not load.";
    count.dataset.tone = shown ? "" : "warn";
  }

  if (!shown) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.className = "empty";
    td.textContent = "No model matches that filter on this machine. Clear it, or turn off “Only what fits”.";
    tr.append(td);
    tbody.append(tr);
  }
}

/* ------------------------------ library ----------------------------- */

function renderQuickRepos() {
  const box = $("#quick-repos");
  if (!box) return;
  box.textContent = "";
  for (const repo of state.quick) {
    const chip = button(repo.split("/").pop(), "chip", () => openRepo(repo));
    chip.title = repo;
    box.append(chip);
  }
}

async function openRepo(repo) {
  const input = $("#repo-input");
  if (input) input.value = repo;
  setView("library");
  await inspect(repo);
}

async function inspect(repo) {
  if (state.inspecting) return;
  const clean = String(repo || "").trim();
  const errorBox = $("#repo-error");
  const panel = $("#repo-panel");
  const buttonEl = $("#inspect-btn");

  if (!/^[A-Za-z0-9][A-Za-z0-9._-]*\/[A-Za-z0-9][A-Za-z0-9._-]*$/.test(clean)) {
    if (errorBox) {
      errorBox.hidden = false;
      errorBox.textContent = "A repository looks like owner/name — for example owner/Model-GGUF.";
    }
    if (panel) panel.hidden = true;
    return;
  }

  state.inspecting = true;
  if (buttonEl) {
    buttonEl.disabled = true;
    buttonEl.textContent = "Reading…";
  }
  if (errorBox) errorBox.hidden = true;

  try {
    const data = await api(`/api/hf?repo=${encodeURIComponent(clean)}`);
    state.repo = data;
    renderRepo(data);
  } catch (error) {
    state.repo = null;
    if (panel) panel.hidden = true;
    if (errorBox) {
      errorBox.hidden = false;
      errorBox.textContent = error.message;
    }
  } finally {
    state.inspecting = false;
    if (buttonEl) {
      buttonEl.disabled = false;
      buttonEl.textContent = "Inspect";
    }
  }
}

function renderRepo(data) {
  const panel = $("#repo-panel");
  if (!panel) return;

  panel.hidden = false;
  $("#repo-name").textContent = data.repo;
  $("#repo-license").textContent = data.license ? `license: ${data.license}` : "license not stated";
  $("#repo-total").textContent = fmtBytes(data.total_bytes);
  $("#repo-files").textContent = `${data.files.length} files`;
  $("#repo-downloads").textContent = `${fmtCount(data.downloads)} downloads · ${fmtCount(data.likes)} likes`;

  const free = (state.machine && state.machine.disk_free_gb ? state.machine.disk_free_gb : 0) * GB;
  const fitsDisk = free > 0 && data.total_bytes <= free;
  const note = $("#repo-fit-note");
  if (note) {
    note.textContent = fitsDisk
      ? `${fmtBytes(data.total_bytes)} fits in ${fmtBytes(free)} free.`
      : `${fmtBytes(data.total_bytes)} needs more than the ${fmtBytes(free)} free at the model folder.`;
    note.dataset.tone = fitsDisk ? "" : "warn";
  }

  const all = $("#download-all");
  if (all) {
    all.textContent = `Download all · ${fmtBytes(data.total_bytes)}`;
    all.disabled = !fitsDisk;
    all.title = fitsDisk ? "" : "Not enough free disk on the model volume.";
  }

  const sort = $("#file-sort");
  if (sort) {
    sort.hidden = false;
    sort.textContent = state.fileSort === "size" ? "Largest first" : "By name";
  }

  renderFiles(data, free);
}

function renderFiles(data, free) {
  const list = $("#file-list");
  if (!list) return;
  list.textContent = "";

  const files = [...data.files].sort((a, b) =>
    state.fileSort === "name"
      ? a.name.localeCompare(b.name)
      : (b.size || 0) - (a.size || 0)
  );

  for (const file of files.slice(0, 400)) {
    const row = document.createElement("div");
    row.className = "file";

    const name = document.createElement("span");
    name.className = "file-name";
    name.textContent = file.name;
    name.title = file.name;

    const size = document.createElement("span");
    size.className = "file-size";
    size.textContent = fmtBytes(file.size);

    const fits = !file.size || file.size <= free;
    const get = button("Get", "btn btn-ghost", () => download(data.repo, [file.name]));
    get.setAttribute("aria-label", `Download ${file.name}`);
    get.disabled = !fits;
    get.title = fits ? "" : "Larger than the free space at the model folder.";

    row.append(name, size, get);
    list.append(row);
  }
}

/* ----------------------------- transfers ---------------------------- */

function hasActive() {
  return state.jobs.some((job) => job.state === "queued" || job.state === "running");
}

function renderJobs() {
  const list = $("#job-list");
  const note = $("#transfer-note");
  if (!list) return;

  const active = state.jobs.filter((job) => job.state === "queued" || job.state === "running").length;
  if (note) {
    note.textContent = active
      ? `${active} in flight · ${state.jobs.length} in this session`
      : state.jobs.length
        ? `${state.jobs.length} finished · nothing in flight`
        : "Nothing in flight.";
  }

  list.textContent = "";

  if (!state.jobs.length) {
    const empty = document.createElement("p");
    empty.className = "empty";
    const strong = document.createElement("strong");
    strong.textContent = "No transfers yet. ";
    empty.append(
      strong,
      document.createTextNode(
        "Inspect a repository in the library, then pick the files you want. Every file is written to the model folder shown above."
      )
    );
    list.append(empty);
    return;
  }

  for (const job of state.jobs) {
    const card = document.createElement("div");
    card.className = "job";
    card.dataset.state = job.state;

    const head = document.createElement("div");
    head.className = "job-head";

    const idBlock = document.createElement("div");
    idBlock.style.minWidth = "0";
    const name = document.createElement("p");
    name.className = "job-name";
    name.textContent = job.file;
    name.title = job.file;
    const repo = document.createElement("p");
    repo.className = "job-repo";
    repo.textContent = job.repo;
    idBlock.append(name, repo);

    const stateEl = document.createElement("span");
    stateEl.className = "job-state";
    stateEl.textContent = job.state === "done" ? "Complete" : job.state;
    head.append(idBlock, stateEl);

    const track = document.createElement("div");
    track.className = "progress";
    track.setAttribute("role", "progressbar");
    track.setAttribute("aria-label", `${job.file} progress`);
    track.setAttribute("aria-valuemin", "0");
    track.setAttribute("aria-valuemax", "100");
    const fill = document.createElement("span");
    const pct =
      job.expected && job.expected > 0
        ? Math.min(100, Math.max(0, (job.done / job.expected) * 100))
        : job.state === "done"
          ? 100
          : 0;
    fill.style.width = `${pct.toFixed(1)}%`;
    track.setAttribute("aria-valuenow", String(Math.round(pct)));
    track.append(fill);

    const foot = document.createElement("div");
    foot.className = "job-foot";

    const detail = document.createElement("span");
    detail.className = "mono";
    const parts = [
      job.expected ? `${fmtBytes(job.done)} of ${fmtBytes(job.expected)}` : fmtBytes(job.done),
      job.state === "running" && job.speed_bps ? `${fmtBytes(job.speed_bps)}/s` : null,
      job.error || null,
    ].filter(Boolean);
    detail.textContent = parts.join(" · ");

    foot.append(detail);
    if (job.state === "queued" || job.state === "running") {
      foot.append(
        button("Cancel", "btn btn-ghost", async () => {
          try {
            await api("/api/jobs/cancel", { method: "POST", body: { id: job.id } });
            await refreshJobs();
          } catch (error) {
            toast(error.message, "bad");
          }
        })
      );
    }

    card.append(head, track, foot);
    list.append(card);
  }
}

async function refreshJobs() {
  try {
    const data = await api("/api/jobs");
    state.jobs = data.jobs || [];
    renderJobs();
    if (hasActive()) startPolling();
    else stopPolling();
  } catch {
    /* a failed poll is not worth a toast */
  }
}

function startPolling() {
  if (state.poll) return;
  state.poll = window.setInterval(refreshJobs, 1100);
}

function stopPolling() {
  if (!state.poll) return;
  window.clearInterval(state.poll);
  state.poll = 0;
  loadStatus();
}

async function download(repo, files) {
  if (!files.length) return;
  try {
    const data = await api("/api/jobs", { method: "POST", body: { repo, files } });
    state.jobs = [...data.jobs, ...state.jobs];
    renderJobs();
    startPolling();
    setView("transfers");
    toast(`Queued ${files.length} file${files.length === 1 ? "" : "s"}.`, "good");
  } catch (error) {
    toast(error.message, "bad");
  }
}

/* ------------------------------ status ------------------------------ */

async function loadStatus() {
  try {
    const data = await api("/api/status");
    state.machine = data.machine;
    state.catalog = data.catalog || [];
    state.quick = data.quick_repos || [];
    state.machine.ollama = data.ollama || [];
    state.settings = data.settings || state.settings;
    state.skills = data.skills || [];
    state.chats = data.chats || [];

    const base = $("#base-url");
    if (base && document.activeElement !== base) base.value = state.settings.base_url;
    const modelInput = $("#chat-model");
    if (modelInput && document.activeElement !== modelInput) modelInput.value = state.settings.model;

    if (!state.chat && state.chats.length) {
      openChat(state.chats[0].id);
    } else {
      renderChat();
    }
    renderRecents();
    renderSkills();
    updateSkillsApplied();

    const names = $("#model-names");
    if (names) {
      names.textContent = "";
      const seen = new Set();
      for (const item of state.machine.ollama || []) {
        if (!item.name || seen.has(item.name)) continue;
        seen.add(item.name);
        const option = document.createElement("option");
        option.value = item.name;
        names.append(option);
      }
    }

    updateChatSub();
    markPreset();
    rebuildModelPicker();
    const keyInput = $("#api-key");
    if (keyInput && state.settings) {
      keyInput.placeholder = state.settings.api_key === "set"
        ? "Saved on this PC — type to replace it"
        : "Local servers usually need none";
    }

    const version = $("#app-version");
    if (version) version.textContent = `${data.app.name} v${data.app.version} · ${data.app.license}`;

    const tokenNote = $("#token-state");
    if (tokenNote) {
      tokenNote.textContent = data.hf_token
        ? " A token is set for this run."
        : " No HF_TOKEN is set for this run.";
    }

    const disk = $("#stat-disk");
    if (disk) disk.title = `Model folder: ${data.machine.models_dir}`;

    renderMachine();
    renderModels();
    renderQuickRepos();
  } catch (error) {
    toast(error.message, "bad");
    const verdict = $("#fit-verdict");
    if (verdict) verdict.textContent = "Machine facts did not load. Is the studio server still running?";
  }
}

const SETUP_STATE_WORD = { ok: "Ready", warn: "Check", missing: "Missing" };

function renderSetup(data) {
  const list = $("#setup-list");
  const status = $("#setup-status");
  if (!list) return;
  list.textContent = "";
  for (const item of data.checks || []) {
    const row = document.createElement("div");
    row.className = "setup-row";
    const dot = document.createElement("span");
    dot.className = "dot";
    dot.dataset.state = item.state;
    dot.setAttribute("aria-hidden", "true");
    const main = document.createElement("span");
    main.className = "setup-main";
    const label = document.createElement("strong");
    label.textContent = item.label;
    const detail = document.createElement("small");
    detail.textContent = item.detail;
    main.append(label, detail);
    const state = document.createElement("span");
    state.className = "setup-state";
    state.dataset.state = item.state;
    state.textContent = SETUP_STATE_WORD[item.state] || item.state;
    row.append(dot, main, state);
    list.append(row);
  }
  if (status) {
    status.textContent = `${data.ready} of ${data.total} ready. Warnings here are optional on most PCs — the studio still runs.`;
    status.dataset.tone = data.ready === data.total ? "good" : "";
  }
}

async function runSetup() {
  const btn = $("#setup-btn");
  const status = $("#setup-status");
  if (btn) btn.disabled = true;
  if (status) { status.textContent = "Checking this PC…"; status.dataset.tone = ""; }
  try {
    renderSetup(await api("/api/setup"));
  } catch (error) {
    if (status) { status.textContent = error.message; status.dataset.tone = "warn"; }
    toast(error.message, "bad");
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function copyDiagnostics() {
  const lines = ["Tanzir AI Studio diagnostics"];
  const m = state.machine;
  if (m) {
    lines.push(`OS: ${m.os} · ${m.arch} · ${m.cores} logical cores`);
    lines.push(`CPU: ${m.cpu}`);
    lines.push(`RAM: ${m.ram_total_gb} GB total · ${m.ram_free_gb} GB free`);
    lines.push(`Model folder: ${m.models_dir} · ${m.disk_free_gb} GB free`);
    lines.push(`Python: ${m.python}`);
  }
  const version = $("#app-version")?.textContent || "";
  if (version) lines.push(`App: ${version}`);
  const base = $("#base-url");
  const model = $("#chat-model");
  if (base) lines.push(`Model server: ${base.value} · ${model ? model.value : ""}`);
  const rows = $$(".setup-row").map((row) => row.textContent.replace(/\s+/g, " ").trim());
  if (rows.length) {
    lines.push("Setup check:");
    for (const row of rows) lines.push(`- ${row}`);
  } else {
    lines.push("Setup check: not run yet");
  }
  lines.push(`Copied: ${new Date().toISOString()}`);
  const text = lines.join("\n");
  const ok = await copyText(text);
  toast(ok ? "Diagnostics copied to the clipboard." : text, ok ? "good" : "bad");
}

async function probe() {
  const btn = $("#probe");
  if (btn) btn.disabled = true;
  try {
    const data = await api("/api/health");
    for (const item of data.endpoints) {
      const lamp = document.querySelector(`.lamp[data-lamp="${item.key}"]`);
      const stateName = item.state === "live" ? "live" : "down";
      if (lamp) {
        const dot = lamp.querySelector(".dot");
        dot.dataset.state = stateName;
        lamp.title = item.detail;
      }
      const presetDot = document.querySelector(`[data-preset-dot="${item.key}"]`);
      if (presetDot) presetDot.dataset.state = stateName;
      const presetState = document.querySelector(`[data-preset-state="${item.key}"]`);
      if (presetState) {
        presetState.dataset.state = stateName;
        presetState.textContent = item.state === "live" ? "Live" : "Down";
      }
    }
    const live = data.endpoints.filter((item) => item.state === "live").length;
    toast(
      live ? `${live} of ${data.endpoints.length} endpoints answered.` : "No endpoint answered just now — that is a real answer, not an error.",
      live ? "good" : ""
    );
  } catch (error) {
    toast(error.message, "bad");
  } finally {
    if (btn) btn.disabled = false;
  }
}

/* ------------------------------ chat -------------------------------- */

function activeModel() {
  const input = $("#chat-model");
  return (input && input.value.trim()) || (state.settings && state.settings.model) || "";
}

function renderChat() {
  const log = $("#chat-log");
  if (!log) return;
  log.textContent = "";

  const messages = (state.chat && state.chat.messages) || [];
  const section = $("#chat");
  if (section) section.dataset.empty = String(!messages.length);
  const starters = $("#starters");
  if (starters) starters.hidden = Boolean(messages.length);
  renderFixit();

  if (!messages.length) {
    const empty = document.createElement("p");
    empty.className = "msg-empty";
    empty.textContent = "Your conversation will appear here. Teach a rule with “always …” and it lands in Skills.";
    log.append(empty);
    return;
  }

  for (const message of messages) {
    const row = document.createElement("div");
    row.className = "msg";
    row.dataset.role = message.role;
    const who = document.createElement("span");
    who.className = "msg-k";
    who.textContent = message.role === "user" ? "You" : activeModel() || "Model";
    const body = document.createElement("div");
    body.className = "msg-body";
    renderMessageBody(body, message.content);
    row.append(who, body);
    log.append(row);
  }
  log.scrollTop = log.scrollHeight;
}

/* Plain text plus fenced code blocks, each with a Copy button.
   Only textContent is used, so model output can never inject HTML. */
function renderMessageBody(el, content) {
  el.textContent = "";
  const parts = String(content || "").split("```");
  parts.forEach((part, index) => {
    if (index % 2 === 1) {
      let body = part.replace(/^\n/, "");
      let lang = "";
      const firstBreak = body.indexOf("\n");
      if (firstBreak > 0) {
        const candidate = body.slice(0, firstBreak).trim();
        if (/^[A-Za-z0-9+#._-]{1,24}$/.test(candidate)) {
          lang = candidate;
          body = body.slice(firstBreak + 1);
        }
      }
      const block = document.createElement("div");
      block.className = "code-block";
      const bar = document.createElement("div");
      bar.className = "code-bar";
      const label = document.createElement("span");
      label.textContent = lang || "code";
      const copy = document.createElement("button");
      copy.type = "button";
      copy.className = "code-copy";
      copy.textContent = "Copy";
      const code = document.createElement("code");
      code.textContent = body.replace(/\n$/, "");
      copy.addEventListener("click", async () => {
        const ok = await copyText(code.textContent);
        copy.textContent = ok ? "Copied" : "Copy failed";
        window.setTimeout(() => { copy.textContent = "Copy"; }, 1600);
      });
      bar.append(label, copy);
      const pre = document.createElement("pre");
      pre.append(code);
      block.append(bar, pre);
      el.append(block);
    } else if (part.trim()) {
      const p = document.createElement("p");
      p.className = "msg-text";
      p.textContent = part;
      el.append(p);
    }
  });
}

function setChatStatus(text, tone = "") {
  const el = $("#chat-status");
  if (!el) return;
  el.textContent = text;
  el.dataset.tone = tone;
}

async function ensureChat() {
  if (state.chat) return state.chat;
  const data = await api("/api/chats", { method: "POST", body: {} });
  state.chat = data.chat;
  state.chats = [data.chat, ...state.chats];
  renderChat();
  return state.chat;
}

async function openChat(chatId) {
  setView("chat");
  try {
    const data = await api(`/api/chat?id=${encodeURIComponent(chatId)}`);
    state.chat = data.chat;
    renderChat();
    renderRecents();
  } catch (error) {
    toast(error.message, "bad");
  }
}

function renderRecents() {
  const boxes = [$("#chat-list"), $("#chat-list-mobile")].filter(Boolean);
  if (!boxes.length) return;
  const items = state.chats.slice(0, 8);
  const mobileCollapsed = $("#toggle-recents")?.getAttribute("aria-expanded") === "false";
  for (const box of boxes) {
    box.textContent = "";
    box.hidden = !items.length || (box.id === "chat-list-mobile" && mobileCollapsed);
  }
  if (!items.length) return;
  const makeRow = (chat) => {
    const row = document.createElement("div");
    row.className = "recent";
    if (state.chat && chat.id === state.chat.id) row.setAttribute("aria-current", "true");

    const open = document.createElement("button");
    open.type = "button";
    open.className = "recent-open";
    open.title = chat.title;
    const title = document.createElement("span");
    title.className = "recent-title";
    title.textContent = chat.title;
    const meta = document.createElement("span");
    meta.className = "recent-meta";
    const when = chat.updated ? new Date(chat.updated * 1000).toLocaleDateString() : "";
    meta.textContent = `${chat.messages} msg${chat.messages === 1 ? "" : "s"}${when ? " · " + when : ""}`;
    open.append(title, meta);
    open.addEventListener("click", () => openChat(chat.id));

    const del = document.createElement("button");
    del.type = "button";
    del.className = "recent-del";
    del.textContent = "Delete";
    del.setAttribute("aria-label", `Delete chat “${chat.title}”`);
    del.addEventListener("click", () => deleteChat(chat.id));

    row.append(open, del);
    return row;
  };
  for (const box of boxes) {
    for (const chat of items) box.append(makeRow(chat));
  }
}

async function deleteChat(chatId) {
  if (!window.confirm("Delete this chat from this PC? The skills it taught stay in Skills.")) return;
  try {
    await api("/api/chat/delete", { method: "POST", body: { chat_id: chatId } });
    state.chats = state.chats.filter((c) => c.id !== chatId);
    if (state.chat && state.chat.id === chatId) {
      state.chat = null;
      if (state.chats.length) openChat(state.chats[0].id);
      else renderChat();
    }
    renderRecents();
  } catch (error) {
    toast(error.message, "bad");
  }
}

function updateSkillsApplied() {
  const el = $("#skills-applied");
  if (!el) return;
  if ($("#use-skills") && !$("#use-skills").checked) {
    el.textContent = "Skills are off for the next message.";
    return;
  }
  const model = activeModel();
  const count = state.skills.filter((s) => s.scope === "global" || s.scope === model).length;
  el.textContent = count
    ? `${count} skill${count === 1 ? "" : "s"} will be added to the next message.`
    : "No skills apply yet; teach one in a message.";
}

/* Start commands that this repo or the server's own docs actually document. */
const START_COMMANDS = {
  "11434": "ollama serve",
  "4000": "free-llm",
  "8081": "bash agent-automation/scripts/start-cyber-models.sh",
  "8080": "bash agent-automation/scripts/start-cyber-models.sh",
};

function chatAddress() {
  try {
    return new URL((state.settings && state.settings.base_url) || "");
  } catch {
    return null;
  }
}

function renderFixit() {
  const box = $("#fixit");
  if (!box) return;
  const empty = $("#chat")?.dataset.empty === "true";
  box.hidden = !empty || state.connLive !== false;
  if (box.hidden) return;

  const addr = chatAddress();
  const host = addr ? addr.host : "The model server";
  const detail = $("#fixit-detail");
  if (detail) {
    detail.textContent = `${host} did not answer. Start it, or point Connections at a server that is running.`;
  }
  const command = addr ? START_COMMANDS[addr.port] || "" : "";
  const copy = $("#fixit-copy");
  if (copy) {
    copy.hidden = !command;
    copy.dataset.cmd = command;
    copy.textContent = command ? `Copy: ${command}` : "Copy start command";
  }
}

async function checkChatConnection() {
  const wanted = state.settings && state.settings.base_url;
  if (!wanted) return;
  let live = null;
  try {
    const data = await api("/api/settings/test", { method: "POST", body: { base_url: wanted } });
    live = Boolean(data.ok);
  } catch {
    live = null; // could not tell: do not claim it is down
  }
  // A slow older probe must not overwrite a newer result.
  if (state.settings && state.settings.base_url === wanted) {
    state.connLive = live;
    renderFixit();
  }
}

function renderAttachments() {
  const box = $("#attachments");
  if (!box) return;
  box.textContent = "";
  const items = [];
  if (state.attachment) {
    items.push({
      kind: "file",
      label: `${state.attachment.name} · ${state.attachment.text.length.toLocaleString()} chars`,
    });
  }
  if (state.image) {
    items.push({ kind: "image", label: state.image.name, thumb: state.image.dataUrl });
  }
  box.hidden = !items.length;
  for (const item of items) {
    const chip = document.createElement("span");
    chip.className = "attachment";
    chip.dataset.kind = item.kind;
    if (item.thumb) {
      const img = document.createElement("img");
      img.src = item.thumb;
      img.alt = "";
      chip.append(img);
    }
    const label = document.createElement("span");
    label.textContent = item.label;
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "attachment-del";
    remove.textContent = "Remove";
    remove.setAttribute("aria-label", `Remove ${item.label}`);
    remove.addEventListener("click", () => {
      if (item.kind === "file") state.attachment = null;
      else state.image = null;
      renderAttachments();
    });
    chip.append(label, remove);
    box.append(chip);
  }
}

function readBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",", 2)[1] || "");
    reader.onerror = () => reject(reader.error || new Error("Could not read the file."));
    reader.readAsDataURL(file);
  });
}

async function attachDocument(file) {
  if (file.size > 4 * 1024 * 1024) {
    toast("Keep attachments under 4 MB.", "bad");
    return;
  }
  try {
    const data = await readBase64(file);
    const res = await api("/api/attach", { method: "POST", body: { name: file.name, data } });
    state.attachment = { name: res.name, text: res.text };
    renderAttachments();
    toast(`${res.name}: ${res.chars.toLocaleString()} characters ready.`, "good");
  } catch (error) {
    toast(error.message, "bad");
  }
}

function attachPicture(file) {
  if (!/^image\/(png|jpeg|webp|gif)$/.test(file.type) || file.size > 3 * 1024 * 1024) {
    toast("A picture must be PNG, JPEG, WebP or GIF under 3 MB.", "bad");
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    state.image = { name: file.name, dataUrl: String(reader.result) };
    renderAttachments();
  };
  reader.onerror = () => toast("Could not read the picture.", "bad");
  reader.readAsDataURL(file);
}

async function reloadChat(chatId) {
  try {
    const fresh = await api(`/api/chat?id=${encodeURIComponent(chatId)}`);
    state.chat = fresh.chat;
    renderChat();
  } catch {
    /* keep the optimistic message */
  }
}

async function sendChat(text) {
  if (state.sending) return;
  const clean = String(text || "").trim();
  if (!clean) return;

  const input = $("#chat-input");
  const sendBtn = $("#send");
  const stopBtn = $("#stop");
  const controller = new AbortController();
  state.sending = true;
  state.streamAbort = controller;
  if (sendBtn) sendBtn.disabled = true;
  if (stopBtn) stopBtn.hidden = false;
  setChatStatus("Waiting for the model server…");

  const attachment = state.attachment;
  const image = state.image;

  const chat = await ensureChat();
  if (input) input.value = "";
  state.attachment = null;
  state.image = null;
  renderAttachments();

  // show both messages immediately, even if the server then fails
  const marker = (image ? " [image]" : "") + (attachment ? ` [file: ${attachment.name}]` : "");
  state.chat.messages.push({ role: "user", content: clean + marker });
  const live = { role: "assistant", content: "" };
  state.chat.messages.push(live);
  renderChat();
  const log = $("#chat-log");
  const liveBody = log && log.lastElementChild ? log.lastElementChild.querySelector(".msg-body") : null;

  let donePayload = null;
  try {
    const res = await fetch("/api/chat/stream", {
      method: "POST",
      cache: "no-store",
      signal: controller.signal,
      headers: { "X-Studio-Token": TOKEN, "Content-Type": "application/json" },
      body: JSON.stringify({
        chat_id: chat.id,
        text: clean,
        use_skills: $("#use-skills") ? $("#use-skills").checked : true,
        image: image ? image.dataUrl : "",
        file_text: attachment ? attachment.text : "",
        file_name: attachment ? attachment.name : "",
      }),
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.error || `The studio answered HTTP ${res.status}.`);
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      let cut;
      while ((cut = buffer.indexOf("\n\n")) >= 0) {
        const block = buffer.slice(0, cut);
        buffer = buffer.slice(cut + 2);
        for (const line of block.split("\n")) {
          if (!line.startsWith("data: ")) continue;
          let payload;
          try {
            payload = JSON.parse(line.slice(6));
          } catch {
            continue;
          }
          if (payload.delta) {
            live.content += payload.delta;
            if (liveBody) {
              liveBody.textContent = live.content;
              if (log) log.scrollTop = log.scrollHeight;
            }
          } else if (payload.error) {
            setChatStatus(payload.error, "warn");
          } else if (payload.done) {
            donePayload = payload;
          }
        }
      }
    }
  } catch (error) {
    if (error.name === "AbortError") {
      setChatStatus("Stopped.", "warn");
    } else {
      setChatStatus(error.message, "warn");
    }
  } finally {
    state.sending = false;
    state.streamAbort = null;
    if (sendBtn) sendBtn.disabled = false;
    if (stopBtn) stopBtn.hidden = true;
  }

  if (donePayload && donePayload.chat) {
    state.chat = donePayload.chat;
    if (donePayload.chats) {
      state.chats = donePayload.chats;
      renderRecents();
    }
    if (donePayload.skills) {
      state.skills = donePayload.skills;
      renderSkills();
    }
    renderChat();
    if (donePayload.learned && donePayload.learned.length) {
      setChatStatus(`Remembered ${donePayload.learned.length} skill${donePayload.learned.length === 1 ? "" : "s"} from this message.`, "good");
    } else if (donePayload.applied && donePayload.applied.length) {
      setChatStatus(`Answered with ${donePayload.applied.length} learned skill${donePayload.applied.length === 1 ? "" : "s"} in the prompt.`);
    } else {
      setChatStatus("");
    }
    return;
  }

  // stopped or failed: let the server record the partial answer, then resync
  await new Promise((resolve) => setTimeout(resolve, 600));
  await reloadChat(chat.id);
}

function setGreeting() {
  const el = $("#greet");
  if (!el) return;
  const hour = new Date().getHours();
  const part = hour < 5 ? "Good night" : hour < 12 ? "Good morning" : hour < 17 ? "Good afternoon" : "Good evening";
  el.textContent = `${part}, Tanzir`;
}

function updateChatSub() {
  const el = $("#chat-sub");
  const link = $("#chat-conn-link");
  if (!el) return;
  const settings = state.settings;
  if (!settings) {
    el.textContent = "Reading the saved connection…";
    return;
  }
  let host = settings.base_url || "";
  try { host = new URL(settings.base_url).host; } catch { /* keep the raw address */ }
  el.textContent = `${settings.model} · ${host}`;
  if (link) link.textContent = host ? `Connected · ${host}` : "Connections";
}

function rebuildModelPicker() {
  const picker = $("#model-picker");
  if (!picker) return;
  const current = activeModel();
  const names = [];
  const seen = new Set();
  const add = (name) => {
    const clean = String(name || "").trim();
    if (!clean || seen.has(clean)) return;
    seen.add(clean);
    names.push(clean);
  };
  add(current);
  for (const name of state.testModels || []) add(name);
  for (const item of (state.machine && state.machine.ollama) || []) add(item.name);
  if (state.settings) add(state.settings.model);

  picker.textContent = "";
  for (const name of names) {
    const option = document.createElement("option");
    option.value = name;
    option.textContent = name;
    picker.append(option);
  }
  if (current) picker.value = current;
}

function markPreset() {
  const base = $("#base-url");
  const value = base ? base.value.trim().replace(/\/+$/, "") : "";
  for (const preset of $$(".preset")) {
    const presetBase = (preset.dataset.base || "").replace(/\/+$/, "");
    const active = Boolean(presetBase) && presetBase === value;
    preset.setAttribute("aria-pressed", String(active));
  }
}

async function testConnection() {
  const base = $("#base-url");
  const keyInput = $("#api-key");
  const status = $("#conn-status");
  const btn = $("#test-conn");
  const typedKey = keyInput && keyInput.value.trim() ? keyInput.value.trim() : undefined;
  if (btn) btn.disabled = true;
  if (status) { status.textContent = "Testing…"; status.dataset.tone = ""; }
  try {
    const data = await api("/api/settings/test", {
      method: "POST",
      body: { base_url: base ? base.value : undefined, api_key: typedKey },
    });
    if (data.models && data.models.length) {
      state.testModels = data.models;
      const names = $("#model-names");
      if (names) {
        for (const name of state.testModels) {
          const option = document.createElement("option");
          option.value = name;
          names.append(option);
        }
      }
      rebuildModelPicker();
    }
    if (status) {
      status.textContent = data.ok ? `${data.detail}. Save to use it for chat.` : `${data.detail}. Check the address, then test again.`;
      status.dataset.tone = data.ok ? "good" : "warn";
    }
    const testedBase = (data.base_url || "").replace(/\/+$/, "");
    const match = $$(".preset").find(
      (preset) => (preset.dataset.base || "").replace(/\/+$/, "") === testedBase
    );
    if (match) {
      const dot = match.querySelector(".dot");
      if (dot) dot.dataset.state = data.ok ? "live" : "down";
      const presetState = match.querySelector(".preset-state");
      if (presetState) {
        presetState.dataset.state = data.ok ? "live" : "down";
        presetState.textContent = data.ok ? "Live" : "Down";
      }
    }
    toast(data.ok ? `Connected: ${data.base_url}` : `Not reachable: ${data.detail}`, data.ok ? "good" : "bad");
  } catch (error) {
    if (status) { status.textContent = error.message; status.dataset.tone = "warn"; }
    toast(error.message, "bad");
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function saveSettings() {
  const base = $("#base-url");
  const model = $("#chat-model");
  const keyInput = $("#api-key");
  const typedKey = keyInput && keyInput.value.trim() ? keyInput.value.trim() : undefined;
  try {
    const data = await api("/api/settings", {
      method: "POST",
      body: {
        base_url: base ? base.value : undefined,
        model: model ? model.value : undefined,
        api_key: typedKey,
      },
    });
    state.settings = data.settings;
    if (base) base.value = data.settings.base_url;
    if (model) model.value = data.settings.model;
    if (keyInput) {
      keyInput.value = "";
      keyInput.placeholder = data.settings.api_key === "set"
        ? "Saved on this PC — type to replace it"
        : "Local servers usually need none";
    }
    updateChatSub();
    markPreset();
    rebuildModelPicker();
    const status = $("#conn-status");
    if (status) { status.textContent = `Saved: ${data.settings.model} at ${data.settings.base_url}`; status.dataset.tone = ""; }
    toast(`Chat will use ${data.settings.model} at ${data.settings.base_url}`, "good");
    checkChatConnection();
  } catch (error) {
    toast(error.message, "bad");
  }
}

async function startNewChat() {
  try {
    const data = await api("/api/chats", { method: "POST", body: {} });
    state.chat = data.chat;
    state.chats = [data.chat, ...state.chats];
    renderChat();
    renderRecents();
    setChatStatus("New chat started.");
    $("#chat-input")?.focus();
  } catch (error) {
    toast(error.message, "bad");
  }
}

/* ----------------------------- skills ------------------------------- */

function renderSkills() {
  const list = $("#skill-list");
  if (!list) return;
  list.textContent = "";

  for (const proposal of state.proposals) {
    const row = document.createElement("div");
    row.className = "skill proposal";
    const wrap = document.createElement("div");
    const text = document.createElement("p");
    text.className = "skill-text";
    text.textContent = proposal.text;
    const meta = document.createElement("p");
    meta.className = "skill-meta";
    meta.textContent = `${proposal.label || "Proposed"} · not kept yet`;
    wrap.append(text, meta);

    const actions = document.createElement("div");
    actions.className = "skill-actions";
    actions.append(
      button("Keep", "btn btn-ghost", () => keepSkill(proposal)),
      button("Dismiss", "btn btn-ghost", () => {
        state.proposals = state.proposals.filter((p) => p.text !== proposal.text);
        renderSkills();
      })
    );
    row.append(wrap, actions);
    list.append(row);
  }

  if (!state.skills.length && !state.proposals.length) {
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.style.borderTop = "0";
    empty.textContent =
      "No skills yet. They appear here when you teach a rule in chat, when the model proposes one, or when you add one above.";
    list.append(empty);
    return;
  }

  for (const skill of state.skills) {
    const row = document.createElement("div");
    row.className = "skill";
    row.dataset.pinned = String(Boolean(skill.pinned));

    const wrap = document.createElement("div");
    const text = document.createElement("p");
    text.className = "skill-text";
    text.textContent = skill.text;
    const meta = document.createElement("p");
    meta.className = "skill-meta";
    const source = document.createElement("span");
    source.className = "tag";
    source.dataset.source = skill.source;
    source.textContent = skill.source === "learned" ? "learned" : skill.source === "pulled" ? "pulled" : "taught";
    const scope = document.createElement("span");
    scope.textContent = skill.scope === "global" ? "every model" : skill.scope;
    const uses = document.createElement("span");
    uses.textContent = `${skill.uses} use${skill.uses === 1 ? "" : "s"}`;
    meta.append(source, scope, uses);
    if (skill.origin) {
      let host = skill.origin;
      try { host = new URL(skill.origin).hostname; } catch { /* keep the raw string */ }
      const origin = document.createElement("span");
      origin.textContent = host;
      origin.title = skill.origin;
      meta.append(origin);
    }
    wrap.append(text, meta);

    const actions = document.createElement("div");
    actions.className = "skill-actions";
    actions.append(
      button(skill.pinned ? "Unpin" : "Pin", "btn btn-ghost", () => updateSkill(skill.id, { pinned: !skill.pinned })),
      button("Delete", "btn btn-ghost", () => deleteSkill(skill.id))
    );

    row.append(wrap, actions);
    list.append(row);
  }
}

async function keepSkill(textOrProposal, source = "user") {
  const proposal = typeof textOrProposal === "string" ? { text: textOrProposal, source } : textOrProposal;
  const text = proposal.text;
  const scopeSelect = $("#skill-scope");
  const scope =
    proposal.source && proposal.source !== "user"
      ? proposal.scope || "global"
      : scopeSelect && scopeSelect.value === "model"
        ? activeModel() || "global"
        : "global";
  try {
    const data = await api("/api/skills", {
      method: "POST",
      body: { text, scope, source: proposal.source || "user", origin: proposal.origin || "" },
    });
    state.skills = data.skills;
    state.proposals = state.proposals.filter((p) => p.text !== text);
    renderSkills();
    updateSkillsApplied();
    const input = $("#skill-input");
    if (input) input.value = "";
    toast("Skill kept. It shapes later answers.", "good");
  } catch (error) {
    toast(error.message, "bad");
  }
}

async function updateSkill(id, changes) {
  try {
    const data = await api("/api/skills/update", { method: "POST", body: { id, ...changes } });
    state.skills = data.skills;
    renderSkills();
  } catch (error) {
    toast(error.message, "bad");
  }
}

async function deleteSkill(id) {
  try {
    const data = await api("/api/skills/delete", { method: "POST", body: { id } });
    state.skills = data.skills;
    renderSkills();
  } catch (error) {
    toast(error.message, "bad");
  }
}

async function distill() {
  const note = $("#skills-note");
  if (!state.chat || !state.chat.messages.length) {
    toast("Say something in chat first, then learn from it.", "bad");
    return;
  }
  const btn = $("#distill");
  if (btn) btn.disabled = true;
  if (note) note.textContent = "Asking the model what is worth keeping…";
  try {
    const data = await api("/api/skills/distill", { method: "POST", body: { chat_id: state.chat.id } });
    state.proposals = (data.proposals || []).map((text) => ({
      text,
      source: "learned",
      origin: "",
      label: "Proposed by the model",
    }));
    renderSkills();
    if (note) note.textContent = state.proposals.length
      ? `${state.proposals.length} proposal${state.proposals.length === 1 ? "" : "s"} below. Keep only what you agree with.`
      : "The model found nothing durable worth keeping.";
  } catch (error) {
    if (note) note.textContent = "";
    toast(error.message, "bad");
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function pullSkill() {
  const input = $("#pull-input");
  const url = (input && input.value.trim()) || "";
  if (!url) {
    toast("Paste a SkillsLLM, mdskills, GitHub or SKILL.md link first.", "bad");
    return;
  }
  const btn = $("#pull-btn");
  const note = $("#skills-note");
  if (btn) { btn.disabled = true; btn.textContent = "Pulling…"; }
  if (note) note.textContent = "Fetching the skill document (text only, nothing runs)…";
  try {
    const data = await api("/api/skills/pull", { method: "POST", body: { url } });
    state.proposals = (data.rules || []).map((text) => ({
      text,
      source: "pulled",
      origin: data.origin,
      label: `From ${data.title}`,
    }));
    renderSkills();
    if (note) {
      note.textContent = `${state.proposals.length} rule${state.proposals.length === 1 ? "" : "s"} from ${data.title}. Keep only what you agree with.`;
    }
  } catch (error) {
    if (note) note.textContent = "";
    toast(error.message, "bad");
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = "Pull"; }
  }
}

/* ------------------------------ chrome ------------------------------ */

function tick() {
  const clock = $("#clock");
  if (!clock) return;
  const now = new Date();
  clock.textContent = now.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
}

const VIEW_IDS = ["chat", "connections", "machine", "models", "skills", "library", "transfers"];
const VIEW_TITLES = {
  chat: "Chat",
  connections: "Connections",
  machine: "Machine",
  models: "Models",
  skills: "Skills",
  library: "Weight library",
  transfers: "Transfers",
};

/* One view at a time, like a desktop app: switching hides the other panes
   instead of scrolling a long page. The hash still records the view so a
   reload or a deep link lands in the same place. */
function setView(id, { focus = false, push = true } = {}) {
  const target = VIEW_IDS.includes(id) ? id : "chat";
  for (const view of VIEW_IDS) {
    const section = document.getElementById(view);
    if (section) section.hidden = view !== target;
  }
  for (const link of $$(".nav-link")) {
    if (link.dataset.view === target) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }
  const main = document.querySelector("main");
  if (main) main.scrollTop = 0;
  document.title = `${VIEW_TITLES[target]} — Tanzir AI Studio — Tanzir Ahmed`;
  if (push) history.replaceState(null, "", `#${target}`);
  if (focus) {
    const heading = document.getElementById(`${target}-label`);
    if (heading) {
      heading.tabIndex = -1;
      heading.focus({ preventScroll: true });
    }
  }
  return target;
}

/* ------------------------------- init ------------------------------- */

function init() {
  tick();
  window.setInterval(tick, 20000);

  setView((location.hash || "#chat").slice(1));
  for (const link of $$('a[href^="#"]')) {
    link.addEventListener("click", (event) => {
      const id = (link.getAttribute("href") || "").slice(1);
      if (!VIEW_IDS.includes(id)) return;
      event.preventDefault();
      setView(id, { focus: true });
      if (link.classList.contains("skip")) $("#chat-input")?.focus();
    });
  }
  window.addEventListener("hashchange", () => {
    setView(location.hash.slice(1), { push: false });
  });

  $("#repo-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    inspect($("#repo-input").value);
  });

  $("#fit-only")?.addEventListener("change", (event) => {
    state.fitOnly = event.target.checked;
    renderModels();
  });

  $("#model-search")?.addEventListener("input", (event) => {
    state.query = event.target.value;
    renderModels();
  });

  $("#probe")?.addEventListener("click", probe);
  $("#setup-btn")?.addEventListener("click", runSetup);
  $("#copy-diag")?.addEventListener("click", copyDiagnostics);
  $("#fixit-again")?.addEventListener("click", checkChatConnection);
  $("#fixit-open")?.addEventListener("click", () => setView("connections", { focus: true }));
  $("#fixit-copy")?.addEventListener("click", async (event) => {
    const command = event.currentTarget.dataset.cmd || "";
    if (!command) return;
    const ok = await copyText(command);
    toast(ok ? `Copied: ${command}` : command, ok ? "good" : "bad");
  });
  $("#reveal")?.addEventListener("click", reveal);
  $("#reveal-2")?.addEventListener("click", reveal);

  $("#chat-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    sendChat($("#chat-input").value);
  });

  $("#stop")?.addEventListener("click", () => {
    if (state.streamAbort) state.streamAbort.abort();
  });

  $("#attach-file")?.addEventListener("click", () => $("#file-input")?.click());
  $("#attach-image")?.addEventListener("click", () => $("#image-input")?.click());
  $("#file-input")?.addEventListener("change", (event) => {
    const files = [...(event.target.files || [])];
    event.target.value = "";
    if (files.length) attachDocument(files[0]);
  });
  $("#image-input")?.addEventListener("change", (event) => {
    const file = event.target.files && event.target.files[0];
    event.target.value = "";
    if (file) attachPicture(file);
  });

  setGreeting();

  $("#chat-input")?.addEventListener("keydown", (event) => {
    const send = event.key === "Enter" && !event.shiftKey;
    if (send || (event.key === "Enter" && (event.ctrlKey || event.metaKey))) {
      event.preventDefault();
      sendChat($("#chat-input").value);
    }
  });

  $("#conn-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    saveSettings();
  });
  $("#test-conn")?.addEventListener("click", testConnection);
  $("#base-url")?.addEventListener("input", markPreset);

  for (const preset of $$(".preset")) {
    preset.addEventListener("click", () => {
      const base = $("#base-url");
      const model = $("#chat-model");
      if (preset.dataset.base && base) base.value = preset.dataset.base;
      if (preset.dataset.model && model) model.value = preset.dataset.model;
      if (preset.dataset.preset === "ollama" && model) {
        const names = ((state.machine && state.machine.ollama) || []).map((item) => item.name).filter(Boolean);
        if (names.length && !names.includes(model.value.trim())) model.value = names[0];
        else if (!names.length && model.value.trim() === "auto") model.value = "deepseek-r1:8b";
      }
      markPreset();
      rebuildModelPicker();
      updateSkillsApplied();
      const status = $("#conn-status");
      if (status) status.textContent = "Preset filled in. Test it, then Connect & save.";
      if (preset.dataset.preset === "custom") base?.focus();
      else if (preset.dataset.preset === "router") model?.focus();
    });
  }

  $("#model-picker")?.addEventListener("change", async (event) => {
    const model = $("#chat-model");
    if (model) model.value = event.target.value;
    updateSkillsApplied();
    await saveSettings();
  });

  for (const starter of $$(".starter")) {
    starter.addEventListener("click", () => {
      const action = starter.dataset.action;
      if (action === "machine") {
        setView("machine", { focus: true });
      } else if (action === "probe") {
        probe();
      } else if (action === "teach") {
        const input = $("#chat-input");
        if (input) {
          input.value = "always ";
          input.focus();
          input.setSelectionRange(input.value.length, input.value.length);
        }
      }
    });
  }

  $("#use-skills")?.addEventListener("change", updateSkillsApplied);
  $("#chat-model")?.addEventListener("input", () => {
    const picker = $("#model-picker");
    const value = $("#chat-model")?.value.trim() || "";
    if (picker && value && [...picker.options].some((option) => option.value === value)) {
      picker.value = value;
    }
    updateSkillsApplied();
  });

  $("#toggle-recents")?.addEventListener("click", (event) => {
    const button = event.currentTarget;
    const open = button.getAttribute("aria-expanded") !== "false";
    button.setAttribute("aria-expanded", String(!open));
    const list = $("#chat-list-mobile");
    if (list) list.hidden = open;
  });

  for (const btn of $$(".js-new-chat")) {
    btn.addEventListener("click", startNewChat);
  }

  $("#skill-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    keepSkill($("#skill-input").value);
  });

  $("#distill")?.addEventListener("click", distill);

  $("#pull-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    pullSkill();
  });

  $("#download-all")?.addEventListener("click", () => {
    if (!state.repo) return;
    download(state.repo.repo, state.repo.files.slice(0, 64).map((file) => file.name));
  });

  $("#file-sort")?.addEventListener("click", () => {
    state.fileSort = state.fileSort === "size" ? "name" : "size";
    const sort = $("#file-sort");
    if (sort) sort.textContent = state.fileSort === "size" ? "Largest first" : "By name";
    if (state.repo) {
      const free = (state.machine && state.machine.disk_free_gb ? state.machine.disk_free_gb : 0) * GB;
      renderFiles(state.repo, free);
    }
  });

  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && /^[1-7]$/.test(event.key)) {
      event.preventDefault();
      setView(VIEW_IDS[Number(event.key) - 1], { focus: true });
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      setView("chat");
      startNewChat();
      return;
    }
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
    if (event.key === "/" && !typing) {
      event.preventDefault();
      $("#model-search")?.focus();
    }
    if (event.key === "Escape" && document.activeElement === $("#model-search")) {
      $("#model-search").value = "";
      state.query = "";
      renderModels();
      document.activeElement.blur();
    }
  });

  loadStatus().then(() => {
    probe();
    refreshJobs();
    runSetup();
    checkChatConnection();
  });
}

async function reveal() {
  try {
    const data = await api("/api/reveal", { method: "POST", body: { target: "models" } });
    toast(`Opened ${data.opened}`, "good");
  } catch (error) {
    toast(error.message, "bad");
  }
}

init();
