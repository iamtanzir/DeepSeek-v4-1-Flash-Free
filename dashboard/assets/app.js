/* ============================================================
   Stack Console — behaviour
   Rules: never render a state that was not measured.
   ============================================================ */
(() => {
  "use strict";

  /* ----------------------------- data ----------------------------- */

  const TIERS = {
    "mac-12gb": {
      name: "Mac 12 GB",
      load: "one model at a time",
      cap: 12,
      next: "Pull <code>deepseek-coder:6.7b-instruct</code> — the only code model that fits 12 GB.",
    },
    "mac-32gb": {
      name: "Mac 32 GB",
      load: "sequential — HIDra, then Wan 2.2",
      cap: 32,
      next: "Start HIDra on <code>:8081</code>, finish the job, then load Wan 2.2. Never both.",
    },
    "mac-256gb": {
      name: "Studio 256 GB",
      load: "all 30B models resident",
      cap: 256,
      next: "Every 30B model fits at once. Flagship needs the SSD-offload path or the API.",
    },
    "mac-512gb": {
      name: "Studio 512 GB",
      load: "all models resident, flagship included",
      cap: 512,
      next: "Flagship fits resident. Keep one model warm and swap the rest — reload cost is the tax.",
    },
    "mac-cluster-3": {
      name: "3-Mac cluster",
      load: "role-based, parallel across nodes",
      cap: 256,
      next: "Route by role: code → 12 GB node, vision and payload → 32 GB, video → 256 GB.",
    },
    "infer-ssd": {
      name: "SSD offload",
      load: "experts streamed from NVMe",
      cap: 16,
      kind: "ssd",
      next: "Stream experts: 128 GB+ RAM (64 GB slower) with the Engram n-gram path, not 288 GB of weights.",
    },
    "nvidia-24gb": {
      name: "NVIDIA 24 GB",
      load: "on demand, 24 GB VRAM + 64 GB RAM",
      cap: 24,
      next: "30B MoE fits with partial offload to system RAM. Watch VRAM before you queue a second job.",
    },
    "oracle-24gb": {
      name: "Oracle 24 GB",
      load: "one model at a time",
      cap: 24,
      next: "One model at a time on the free tier. Keep the tunnel closed until you need it.",
    },
  };

  const MODELS = [
    {
      id: "deepseek-coder:6.7b-instruct",
      shape: "Dense · 6.7B",
      floor: 8,
      floorText: "8 GB",
      runtime: "Ollama · 11434",
      task: "Code completion and refactors",
    },
    {
      id: "qwen2.5-vl:7b",
      shape: "Dense · 7B",
      floor: 8,
      floorText: "8 GB",
      runtime: "Ollama · 11434",
      task: "Vision, screenshots, documents",
    },
    {
      id: "deepseek-coder:33b",
      shape: "Dense · 33B",
      floor: 24,
      floorText: "24 GB",
      runtime: "Ollama · 11434",
      task: "Harder code work, slower",
    },
    {
      id: "qwen3-coder:30b-a3b-instruct",
      shape: "MoE · 30B (3B active)",
      floor: 24,
      floorText: "24 GB",
      runtime: "Ollama · 11434",
      task: "Agentic coding, tool calls",
    },
    {
      id: "hidra-30b-a3b",
      shape: "MoE · 30B (3B active)",
      floor: 24,
      floorText: "24 GB",
      runtime: "llama.cpp · 8081",
      task: "Payload work — authorized labs only",
    },
    {
      id: "lorea-30b-a3b",
      shape: "MoE · 30B (3B active)",
      floor: 24,
      floorText: "24 GB",
      runtime: "MLX · 8080",
      task: "Ethical review — authorized labs only",
    },
    {
      id: "wan2.2-ti2v-5b",
      shape: "Dense · 5B",
      floor: 16,
      floorText: "16 GB",
      runtime: "local video pipeline",
      task: "Text/image to video",
    },
    {
      id: "qwen3.6:35b",
      shape: "Dense · 35B",
      floor: 24,
      floorText: "24 GB",
      runtime: "SSD-offload runtime",
      task: "General reasoning on limited RAM",
    },
    {
      id: "deepseek-v4.1-flash",
      shape: "MoE · 763B",
      floor: null,
      floorText: "128 GB+ · SSD",
      floorHint: "512 GB+ for Q4/Q8 (500.7 / 508.4 GB) · 288 GB legacy IQ1_M · 128 GB+ RAM with Engram SSD-offload (64 GB slower)",
      runtime: "Ollama :cloud · API · llama.cpp",
      task: "Flagship general model",
      special: { "infer-ssd": "ssd", "mac-512gb": "fits", "mac-cluster-3": "distributed" },
    },
    {
      id: "muse-spark-open:816b",
      shape: "MoE · 816B",
      floor: 256,
      floorText: "250–316 GB · 2-bit",
      floorHint: "1-bit 180–212 GB · 2-bit 250–316 GB · 4-bit 512 GB · 8-bit 870–950 GB (official Unsloth guide)",
      runtime: "MLX · GGUF · llama.cpp",
      task: "Research / large-model experiments",
      special: { "infer-ssd": "ssd", "mac-cluster-3": "distributed" },
    },
  ];

  const FIT_LABEL = {
    fits: "Fits",
    ssd: "SSD path",
    distributed: "Distributed",
    experimental: "Experimental",
    "too-large": "Too large",
    unset: "Pick a profile",
  };

  const ENDPOINTS = {
    ollama: { url: "http://127.0.0.1:11434/api/tags", port: "11434" },
    hidra: { url: "http://127.0.0.1:8081/v1/models", port: "8081" },
    lorea: { url: "http://127.0.0.1:8080/v1/models", port: "8080" },
    n8n: { url: "http://127.0.0.1:5678/healthz", port: "5678" },
  };

  const COMMANDS = [
    {
      cmd: "ollama pull deepseek-r1:8b",
      why: "The lite general model that actually exists in Ollama.",
    },
    {
      cmd: "OLLAMA_CONTEXT_LENGTH=65536 ollama serve",
      why: "Nod and agent workflows need a 64K window, not the 4K default.",
    },
    {
      cmd: "bash scripts/start-cyber-models.sh",
      why: "Brings up HIDra on :8081 and LOREA on :8080. Authorized labs only.",
    },
    {
      cmd: "python multi-agent/router.py --profile mac-256gb --task code",
      why: "Picks the model list for one profile and task from router-config.json.",
    },
    {
      cmd: "bash scripts/stack-status.sh",
      why: "Probes all four endpoints from the shell and writes stack.json for this page.",
    },
    {
      cmd: "bash scripts/verify-docs.sh",
      why: "Fails the build if a doc drifts from a verified claim.",
    },
    {
      cmd: "python3 -m http.server 4321 --directory dashboard",
      why: "Serves this console. Open http://127.0.0.1:4321 afterwards.",
    },
  ];

  /* --------------------------- helpers ---------------------------- */

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  const store = {
    get(key, fallback) {
      try {
        const v = localStorage.getItem(key);
        return v === null ? fallback : v;
      } catch {
        return fallback;
      }
    },
    set(key, value) {
      try {
        localStorage.setItem(key, value);
      } catch {
        /* private mode — state stays in memory */
      }
    },
  };

  /* ------------------------- models table ------------------------- */

  const tbody = $("#model-rows");

  function fitFor(model, tierId) {
    if (model.experimental) {
      return model.experimental.includes(tierId) ? "experimental" : "too-large";
    }
    if (model.special && model.special[tierId]) {
      return model.special[tierId];
    }
    if (!tierId) return "unset";
    const tier = TIERS[tierId];
    if (!tier) return "unset";
    if (tier.kind === "ssd") {
      return model.floor !== null && model.floor <= tier.cap ? "fits" : "ssd";
    }
    return model.floor !== null && model.floor <= tier.cap ? "fits" : "too-large";
  }

  function renderModels() {
    const tierId = state.tier;
    tbody.replaceChildren();

    for (const model of MODELS) {
      const fit = fitFor(model, tierId);
      const tr = document.createElement("tr");
      tr.dataset.fit = fit;

      const th = document.createElement("th");
      th.scope = "row";
      const nameWrap = document.createElement("span");
      nameWrap.className = "model-name";
      const idEl = document.createElement("span");
      idEl.className = "id";
      idEl.textContent = model.id;
      const taskEl = document.createElement("span");
      taskEl.className = "task";
      taskEl.textContent = model.task;
      nameWrap.append(idEl, taskEl);
      th.append(nameWrap);

      const shape = document.createElement("td");
      shape.dataset.label = "Shape";
      shape.textContent = model.shape;

      const floor = document.createElement("td");
      floor.className = "num mono";
      floor.dataset.label = "Memory floor";
      floor.textContent = model.floorText;
      if (model.floorHint) {
        floor.title = model.floorHint;
        const hint = document.createElement("span");
        hint.className = "sr-only";
        hint.textContent = ` (${model.floorHint})`;
        floor.append(hint);
      }

      const runtime = document.createElement("td");
      runtime.dataset.label = "Runtime";
      runtime.className = "mono";
      runtime.textContent = model.runtime;

      const fitCell = document.createElement("td");
      fitCell.dataset.label = "Fit";
      fitCell.append(fitBadge(fit));

      tr.append(th, shape, floor, runtime, fitCell);

      if (state.fitOnly && fit !== "fits" && fit !== "ssd" && fit !== "distributed") {
        tr.classList.add("is-hidden");
      }
      tbody.append(tr);
    }

    updateTierLine();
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

  function updateTierLine() {
    const tier = TIERS[state.tier];
    const nameEl = $("#tier-name");
    const loadEl = $("#tier-load");
    const nextEl = $("#next-action");

    if (!tier) {
      nameEl.textContent = "No profile selected";
      loadEl.textContent = "Choose a machine to filter this table.";
      nextEl.textContent = "Select a hardware profile below to see what fits.";
      return;
    }

    const rows = MODELS.map((m) => fitFor(m, state.tier));
    const fits = rows.filter((f) => f === "fits" || f === "ssd" || f === "distributed").length;

    nameEl.textContent = tier.name;
    loadEl.textContent = `${tier.load} · ${fits} of ${MODELS.length} models usable`;
    nextEl.innerHTML = tier.next;
  }

  /* --------------------------- chips ------------------------------ */

  function paintChips() {
    for (const chip of $$(".chip")) {
      chip.setAttribute("aria-pressed", String(chip.dataset.tier === state.tier));
    }
  }

  function setTier(id) {
    state.tier = state.tier === id ? null : id;
    if (state.tier) store.set("stack.tier", state.tier);
    else store.set("stack.tier", "");
    paintChips();
    renderModels();
  }

  /* ------------------------- endpoint probes ---------------------- */

  function paintEndpoint(key, stateName, detail) {
    const lamp = $(`.lamp[data-lamp="${key}"] .dot`);
    if (lamp) lamp.dataset.state = stateName;

    const row = $(`tr[data-endpoint="${key}"] .state`);
    if (!row) return;
    row.dataset.state = stateName;
    const dot = row.querySelector(".dot") || document.createElement("span");
    dot.className = "dot";
    dot.setAttribute("aria-hidden", "true");
    const text = document.createTextNode(detail);
    row.replaceChildren(dot, text);
    row.closest("tr").dataset.state = stateName;
  }

  function note(text, tone) {
    const el = $("#probe-note");
    el.textContent = text;
    if (tone) el.dataset.tone = tone;
    else delete el.dataset.tone;
  }

  async function probe(key) {
    const endpoint = ENDPOINTS[key];
    if (!endpoint) return "unknown";

    paintEndpoint(key, "checking", "Checking…");

    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 2600);
    const started = performance.now();

    try {
      const res = await fetch(endpoint.url, {
        signal: ctrl.signal,
        mode: "cors",
        cache: "no-store",
        credentials: "omit",
      });
      const ms = Math.round(performance.now() - started);
      if (res.ok) {
        paintEndpoint(key, "live", `Live · ${ms} ms`);
        return "live";
      }
      paintEndpoint(key, "down", `Down · HTTP ${res.status}`);
      return "down";
    } catch (err) {
      if (err && err.name === "AbortError") {
        paintEndpoint(key, "down", "Timeout · 2.6 s");
        return "down";
      }
      paintEndpoint(key, "blocked", "Blocked by CORS");
      return "blocked";
    } finally {
      clearTimeout(timer);
    }
  }

  async function probeAll() {
    const btn = $("#probe-all");
    btn.disabled = true;
    btn.textContent = "Probing…";
    note("Measuring four endpoints. The browser can only see what reaches it.");

    const results = await Promise.all(Object.keys(ENDPOINTS).map((k) => probe(k)));
    const live = results.filter((r) => r === "live").length;
    const blocked = results.filter((r) => r === "blocked").length;
    const down = results.filter((r) => r === "down").length;

    const parts = [`${live} live`, `${blocked} blocked by CORS`, `${down} unreachable`];
    let text = `Probe finished — ${parts.join(", ")}.`;

    if (blocked > 0) {
      text +=
        " A blocked row means the server answered but did not allow this origin. Confirm from the shell: bash scripts/stack-status.sh";
    }
    if (live === 4) {
      text = "Probe finished — all four endpoints answered. The stack is up.";
    }

    note(text, live === 4 ? null : "warn");
    btn.disabled = false;
    btn.textContent = "Probe all four";
  }

  /* ------------------------- stack.json --------------------------- */

  async function loadStatusFile() {
    let data;
    try {
      const res = await fetch("stack.json", { cache: "no-store" });
      if (!res.ok) return;
      data = await res.json();
    } catch {
      return;
    }
    if (!data || !data.endpoints || Object.keys(data.endpoints).length === 0) {
      // Placeholder file (generated_at: null) — nothing was measured, so say nothing.
      return;
    }

    for (const [key, value] of Object.entries(data.endpoints)) {
      if (!ENDPOINTS[key] || !value) continue;
      const stateName = value.state === "live" ? "live" : "down";
      const detail =
        stateName === "live"
          ? `Live · ${Number(value.latency_ms || 0)} ms · from stack.json`
          : `Down · ${value.reason || "from stack.json"}`;
      paintEndpoint(key, stateName, detail);
    }

    const stamp = data.generated_at ? ` Generated ${data.generated_at}.` : "";
    note(`Status read from stack.json — measured by scripts/stack-status.sh.${stamp}`);
  }

  /* --------------------------- commands --------------------------- */

  function renderCommands() {
    const list = $("#cmd-list");
    for (const item of COMMANDS) {
      const li = document.createElement("li");
      li.className = "cmd";

      const main = document.createElement("div");
      main.className = "cmd-main";
      const code = document.createElement("code");
      code.className = "cmd-code";
      code.textContent = item.cmd;
      const why = document.createElement("span");
      why.className = "cmd-why";
      why.textContent = item.why;
      main.append(code, why);

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cmd-copy";
      btn.textContent = "Copy";
      btn.setAttribute("aria-label", `Copy command: ${item.cmd}`);
      btn.addEventListener("click", () => copy(btn, item.cmd));

      li.append(main, btn);
      list.append(li);
    }
  }

  async function copy(btn, text) {
    let ok = false;
    try {
      await navigator.clipboard.writeText(text);
      ok = true;
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.append(ta);
      ta.select();
      try {
        ok = document.execCommand("copy");
      } catch {
        ok = false;
      }
      ta.remove();
    }

    btn.dataset.copied = String(ok);
    btn.textContent = ok ? "Copied" : "Select";
    setTimeout(() => {
      btn.dataset.copied = "false";
      btn.textContent = "Copy";
    }, 1600);
  }

  /* ------------------------- nav + clock -------------------------- */

  function watchSections() {
    const links = new Map($$(".nav-link").map((a) => [a.getAttribute("href").slice(1), a]));
    const sections = $$("main section[id]");
    if (!("IntersectionObserver" in window)) return;

    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          const link = links.get(entry.target.id);
          if (!link) continue;
          for (const a of links.values()) a.removeAttribute("aria-current");
          link.setAttribute("aria-current", "true");
        }
      },
      { rootMargin: "-20% 0px -65% 0px", threshold: 0 }
    );
    for (const section of sections) io.observe(section);
  }

  function tickClock() {
    const el = $("#clock");
    const d = new Date();
    el.textContent = `${String(d.getHours()).padStart(2, "0")}:${String(
      d.getMinutes()
    ).padStart(2, "0")}`;
  }

  /* ------------------------- depth (3D) -------------------------- */

  function tilt() {
    const card = $(".masthead");
    if (!card) return;
    const fine = window.matchMedia("(hover: hover) and (pointer: fine)");
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (!fine.matches || calm.matches) return;

    let raf = 0;
    card.addEventListener("pointermove", (e) => {
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5;
      const y = (e.clientY - r.top) / r.height - 0.5;
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        card.style.transform = `perspective(1300px) rotateX(${(-y * 2.4).toFixed(2)}deg) rotateY(${(x * 2.6).toFixed(2)}deg)`;
      });
    });
    card.addEventListener("pointerleave", () => {
      cancelAnimationFrame(raf);
      card.style.transform = "";
    });
  }

  /* ----------------------------- boot ----------------------------- */

  const state = {
    tier: store.get("stack.tier", "") || null,
    fitOnly: store.get("stack.fitOnly", "false") === "true",
  };

  function init() {
    renderModels();
    paintChips();
    renderCommands();
    watchSections();
    tilt();
    tickClock();
    setInterval(tickClock, 20000);

    for (const chip of $$(".chip")) {
      chip.addEventListener("click", () => setTier(chip.dataset.tier));
    }

    const fitOnly = $("#fit-only");
    fitOnly.checked = state.fitOnly;
    fitOnly.addEventListener("change", () => {
      state.fitOnly = fitOnly.checked;
      store.set("stack.fitOnly", String(state.fitOnly));
      renderModels();
    });

    for (const btn of $$("[data-probe]")) {
      btn.addEventListener("click", () => probe(btn.dataset.probe));
    }
    $("#probe-all").addEventListener("click", probeAll);

    loadStatusFile();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
