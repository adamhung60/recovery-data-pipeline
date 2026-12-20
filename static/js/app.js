(function () {
  "use strict";

  // 1. Theme toggle
  const themeToggle = document.getElementById("themeToggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const cur = document.documentElement.getAttribute("data-theme") || "light";
      const next = cur === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("rdp-theme", next);
      window.dispatchEvent(new CustomEvent("rdp-theme-change", { detail: next }));
    });
  }

  // 2. Mobile sidebar toggle
  const menuBtn = document.getElementById("mobileMenuBtn");
  const sidebar = document.getElementById("sidebar");
  if (menuBtn && sidebar) {
    menuBtn.addEventListener("click", () => sidebar.classList.toggle("open"));
    document.addEventListener("click", (e) => {
      if (sidebar.classList.contains("open") && !sidebar.contains(e.target) && !menuBtn.contains(e.target)) {
        sidebar.classList.remove("open");
      }
    });
  }

  // 3. TOC Scrollspy
  const tocLinks = Array.from(document.querySelectorAll(".toc-link"));
  if (tocLinks.length > 0 && "IntersectionObserver" in window) {
    const headings = tocLinks
      .map((a) => document.getElementById(a.getAttribute("href").slice(1)))
      .filter(Boolean);
    const setActive = (id) => {
      tocLinks.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + id));
    };
    const obs = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting);
        if (visible.length > 0) setActive(visible[0].target.id);
      },
      { rootMargin: "-80px 0px -65% 0px", threshold: 0 }
    );
    headings.forEach((h) => obs.observe(h));
  }

  // 4. Client-side instant search
  const searchModal = document.getElementById("searchModal");
  const searchTrigger = document.getElementById("searchTrigger");
  const searchBackdrop = document.getElementById("searchBackdrop");
  const searchClose = document.getElementById("searchClose");
  const searchInput = document.getElementById("searchInput");
  const searchResults = document.getElementById("searchResults");
  let searchCache = null;

  function resolveFromPage(targetOutput) {
    const cur = document.body.getAttribute("data-page-output") || "index.html";
    const depth = cur.split("/").length - 1;
    const prefix = depth > 0 ? "../".repeat(depth) : "";
    return prefix + targetOutput;
  }

  async function ensureSearchIndex() {
    if (searchCache) return searchCache;
    const url = document.body.getAttribute("data-search-index") || "search-index.json";
    const res = await fetch(url);
    searchCache = await res.json();
    return searchCache;
  }

  function renderResults(query, docs) {
    const q = query.trim().toLowerCase();
    const matches = !q
      ? docs
      : docs.filter(
          (d) =>
            d.title.toLowerCase().includes(q) ||
            d.subtitle.toLowerCase().includes(q) ||
            d.text.toLowerCase().includes(q)
        );
    if (matches.length === 0) {
      searchResults.innerHTML = '<div class="search-empty">No matching sections found.</div>';
      return;
    }
    searchResults.innerHTML = matches
      .slice(0, 10)
      .map(
        (d) =>
          `<a class="search-item" href="${resolveFromPage(d.output)}">` +
          `<div class="search-item-title">${d.title}</div>` +
          `<div class="search-item-sub">${d.subtitle || d.eyebrow}</div>` +
          `</a>`
      )
      .join("");
  }

  async function openSearch() {
    if (!searchModal) return;
    searchModal.hidden = false;
    searchInput.value = "";
    searchInput.focus();
    const docs = await ensureSearchIndex();
    renderResults("", docs);
  }
  function closeSearch() {
    if (searchModal) searchModal.hidden = true;
  }

  if (searchTrigger) searchTrigger.addEventListener("click", openSearch);
  if (searchBackdrop) searchBackdrop.addEventListener("click", closeSearch);
  if (searchClose) searchClose.addEventListener("click", closeSearch);
  if (searchInput) {
    searchInput.addEventListener("input", async () => {
      const docs = await ensureSearchIndex();
      renderResults(searchInput.value, docs);
    });
  }
  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      openSearch();
    } else if (e.key === "Escape" && searchModal && !searchModal.hidden) {
      closeSearch();
    }
  });

  // 5. Interactive Synchronized Video + Telemetry Timeline Player & Triptych / Gallery
  async function initInteractiveMedia() {
    const nodes = document.querySelectorAll(".interactive-media[data-spec]");
    for (const el of nodes) {
      const kind = el.getAttribute("data-widget");
      const specUrl = el.getAttribute("data-spec");
      const rootPrefix = el.getAttribute("data-root") || ".";
      try {
        const spec = await (await fetch(specUrl)).json();
        if (kind === "video-sync") mountVideoSync(el, spec, rootPrefix);
        else if (kind === "video-triptych") mountVideoTriptych(el, spec, rootPrefix);
        else if (kind === "video-gallery") mountVideoGallery(el, spec, rootPrefix);
      } catch (err) {
        el.innerHTML = `<div class="media-placeholder"><div class="placeholder-sub">Could not load media spec: ${specUrl}</div></div>`;
      }
    }
  }

  function joinPath(prefix, rel) {
    if (!prefix || prefix === ".") return rel;
    return prefix.replace(/\/$/, "") + "/" + rel.replace(/^\//, "");
  }

  function mountVideoSync(el, spec, rootPrefix) {
    const fps = spec.fps || 16;
    const nSteps = spec.steps || 1;
    const panes = (spec.videos || [])
      .map(
        (v) =>
          `<div class="vs-pane"><video muted playsinline loop preload="metadata" src="${joinPath(rootPrefix, v.src)}"></video>` +
          `<span class="vs-pane-label">${v.label}</span></div>`
      )
      .join("");
    el.innerHTML =
      `<div class="vs-shell">` +
      `<div class="vs-video-row">${panes}</div>` +
      `<div class="vs-controls">` +
      `<button class="vs-btn" data-act="toggle">Play</button>` +
      `<input class="vs-scrubber" type="range" min="0" max="${nSteps - 1}" value="0" step="1" />` +
      `<span class="vs-readout">step 0 / ${nSteps - 1}</span>` +
      `</div>` +
      `<div class="vs-canvas-wrap"><canvas class="vs-canvas"></canvas></div>` +
      `</div>`;

    const videos = Array.from(el.querySelectorAll("video"));
    const btn = el.querySelector('[data-act="toggle"]');
    const scrub = el.querySelector(".vs-scrubber");
    const readout = el.querySelector(".vs-readout");
    const canvas = el.querySelector(".vs-canvas");
    const ctx = canvas.getContext("2d");

    function drawTimeline(curStep) {
      const dpr = window.devicePixelRatio || 1;
      const w = canvas.clientWidth || 680;
      const h = canvas.clientHeight || 150;
      if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
        canvas.width = w * dpr;
        canvas.height = h * dpr;
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      const pad = { l: 38, r: 12, t: 18, b: 24 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;
      const xOf = (s) => pad.l + (s / Math.max(1, nSteps - 1)) * pw;

      // Shaded intervals (disturbance window, kept clip, etc.)
      for (const band of spec.bands || []) {
        ctx.fillStyle = band.color || "rgba(239,68,68,0.14)";
        const x0 = xOf(band.start);
        const x1 = xOf(band.end);
        ctx.fillRect(x0, pad.t, Math.max(2, x1 - x0), ph);
        if (band.label) {
          ctx.fillStyle = band.textColor || "#64748b";
          ctx.font = "600 10.5px Inter, sans-serif";
          ctx.fillText(band.label, x0 + 4, pad.t + 12);
        }
      }

      // Telemetry series
      for (const s of spec.series || []) {
        const vals = s.values || [];
        const vmax = s.max || Math.max(1e-6, ...vals);
        ctx.strokeStyle = s.color || "#1d5fd6";
        ctx.lineWidth = 2;
        ctx.beginPath();
        vals.forEach((v, idx) => {
          const x = xOf(idx);
          const y = pad.t + ph - (Math.min(v, vmax) / vmax) * ph;
          if (idx === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.stroke();
      }

      // Playhead cursor
      const cx = xOf(curStep);
      ctx.strokeStyle = "#1d5fd6";
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.moveTo(cx, pad.t - 4);
      ctx.lineTo(cx, pad.t + ph + 2);
      ctx.stroke();
    }

    function syncToStep(step) {
      const t = step / fps;
      videos.forEach((v) => {
        if (Math.abs(v.currentTime - t) > 0.04) v.currentTime = t;
      });
      const ph = (spec.phases && spec.phases[step]) ? ` · ${spec.phases[step]}` : "";
      readout.textContent = `step ${step} / ${nSteps - 1}${ph}`;
      scrub.value = String(step);
      drawTimeline(step);
    }

    btn.addEventListener("click", () => {
      const lead = videos[0];
      if (!lead) return;
      if (lead.paused) {
        videos.forEach((v) => v.play());
        btn.textContent = "Pause";
      } else {
        videos.forEach((v) => v.pause());
        btn.textContent = "Play";
      }
    });

    scrub.addEventListener("input", () => syncToStep(Number(scrub.value)));
    canvas.addEventListener("click", (e) => {
      const rect = canvas.getBoundingClientRect();
      const frac = Math.max(0, Math.min(1, (e.clientX - rect.left - 38) / Math.max(1, rect.width - 50)));
      syncToStep(Math.round(frac * (nSteps - 1)));
    });

    if (videos[0]) {
      videos[0].addEventListener("timeupdate", () => {
        const step = Math.min(nSteps - 1, Math.round(videos[0].currentTime * fps));
        scrub.value = String(step);
        const ph = (spec.phases && spec.phases[step]) ? ` · ${spec.phases[step]}` : "";
        readout.textContent = `step ${step} / ${nSteps - 1}${ph}`;
        drawTimeline(step);
      });
    }
    drawTimeline(0);
    window.addEventListener("resize", () => drawTimeline(Number(scrub.value)));
  }

  function mountVideoTriptych(el, spec, rootPrefix) {
    const panes = (spec.videos || [])
      .map(
        (v) =>
          `<div class="vs-pane"><video muted playsinline loop autoplay preload="metadata" src="${joinPath(rootPrefix, v.src)}"></video>` +
          `<span class="vs-pane-label">${v.label}</span></div>`
      )
      .join("");
    el.innerHTML = `<div class="vs-shell"><div class="vs-video-row">${panes}</div></div>`;
  }

  function mountVideoGallery(el, spec, rootPrefix) {
    const cards = (spec.items || [])
      .map(
        (it) =>
          `<div class="vg-card">` +
          `<video muted playsinline loop controls preload="metadata" src="${joinPath(rootPrefix, it.src)}"></video>` +
          `<div class="vg-meta">` +
          `<span class="vg-badge ${it.status || "accepted"}">${it.badge || it.status || "Example"}</span>` +
          `<div class="vg-title">${it.title}</div>` +
          `<p class="vg-desc">${it.description || ""}</p>` +
          `</div></div>`
      )
      .join("");
    el.innerHTML = `<div class="vg-grid">${cards}</div>`;
  }

  initInteractiveMedia();
})();
