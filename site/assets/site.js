"use strict";

/* Honest download state: the button only promises a file that is really there. */

(() => {
  const btn = document.getElementById("download-btn");
  const meta = document.getElementById("download-meta");
  const note = document.getElementById("download-note");
  if (!btn || !meta || !note) return;

  const href = btn.getAttribute("href");

  const fmt = (bytes) => {
    if (!bytes) return "";
    const mb = bytes / 1024 ** 2;
    return `${mb < 10 ? mb.toFixed(1) : Math.round(mb)} MB`;
  };

  fetch(href, { method: "HEAD", cache: "no-store" })
    .then((res) => {
      if (!res.ok) throw new Error(String(res.status));
      const size = Number(res.headers.get("content-length") || 0);
      const parts = [".exe", "Windows 10/11", fmt(size) || "portable", "free"];
      meta.textContent = parts.join(" · ");
    })
    .catch(() => {
      btn.setAttribute("aria-disabled", "true");
      btn.setAttribute("href", "#");
      meta.textContent = "build not published yet";
      note.textContent =
        "The .exe is not in this deployment yet. Build it from source (desktop/README.md) or publish it first.";
      note.dataset.tone = "warn";
    });

  // The checksum file is written by scripts/build-site.ps1 next to the exe.
  const sums = document.getElementById("checksum-link");
  if (sums) {
    fetch(sums.getAttribute("href"), { method: "HEAD", cache: "no-store" })
      .then((res) => {
        if (!res.ok) sums.hidden = true;
      })
      .catch(() => {
        sums.hidden = true;
      });
  }
})();
