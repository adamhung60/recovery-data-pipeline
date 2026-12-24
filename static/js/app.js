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

  // 5. Unified Scrubbable Video + Colored Timeline Player
  async function initInteractiveMedia() {
    const nodes = document.querySelectorAll(".interactive-media[data-widget]");
    for (const el of nodes) {
      const kind = el.getAttribute("data-widget");
      const specUrl = el.getAttribute("data-spec");
      const rootPrefix = el.getAttribute("data-root") || ".";
      try {
        if (kind === "video-player") {
          const fps = parseFloat(el.getAttribute("data-fps") || "0") || null;
          const steps = parseInt(el.getAttribute("data-steps") || "0", 10) || null;
          const spec = {
            fps: fps,
            steps: steps,
            videos: [
              {
                src: el.getAttribute("data-src"),
                poster: el.getAttribute("data-poster") || "",
                label: el.getAttribute("data-label") || "",
              },
            ],
            bands: [],
            directSrc: true,
          };
          mountScrubPlayer(el, spec, rootPrefix);
        } else if (specUrl) {
          const spec = await (await fetch(specUrl)).json();
          if (kind === "video-sync") mountScrubPlayer(el, spec, rootPrefix);
          else if (kind === "video-triptych") mountScrubPlayer(el, spec, rootPrefix);
          else if (kind === "video-gallery") mountVideoGallery(el, spec, rootPrefix);
        }
      } catch (err) {
        el.innerHTML = `<div class="media-placeholder"><div class="placeholder-sub">Could not load media spec: ${specUrl || ""}</div></div>`;
      }
    }
  }

  function joinPath(prefix, rel) {
    if (!rel) return "";
    if (!prefix || prefix === ".") return rel;
    return prefix.replace(/\/$/, "") + "/" + rel.replace(/^\//, "");
  }

  function formatSec(sec) {
    if (!isFinite(sec) || sec < 0) return "0.0s";
    return `${sec.toFixed(1)}s`;
  }

  function mountScrubPlayer(el, spec, rootPrefix) {
    const fps = spec.fps || null;
    const nSteps = spec.steps ? Math.max(1, spec.steps) : null;
    const bands = spec.bands || [];
    const videosList = spec.videos || [];
    const singleCls = videosList.length <= 1 ? " vs-video-row-single" : "";

    const panes = videosList
      .map((v) => {
        const src = spec.directSrc ? v.src : joinPath(rootPrefix, v.src);
        const poster = v.poster
          ? ` poster="${spec.directSrc ? v.poster : joinPath(rootPrefix, v.poster)}"`
          : "";
        const labelHtml = v.label ? `<span class="vs-pane-label">${v.label}</span>` : "";
        return `<div class="vs-pane"><video muted playsinline loop autoplay preload="metadata"${poster} src="${src}"></video>${labelHtml}</div>`;
      })
      .join("");

    const segsHtml =
      bands.length > 0 && nSteps
        ? bands
            .map((b) => {
              const denom = Math.max(1, nSteps - 1);
              const left = (b.start / denom) * 100;
              const width = Math.max(0.8, ((b.end - b.start) / denom) * 100);
              return `<span class="vs-phase-seg" style="left:${left}%;width:${width}%;background:${b.solidColor || b.color || "#94a3b8"};"></span>`;
            })
            .join("")
        : `<span class="vs-phase-fill" style="width:0%;"></span>`;

    const legendHtml = bands
      .filter((b) => b.label)
      .map(
        (b) =>
          `<span class="vs-legend-item"><span class="vs-legend-dot" style="background:${b.solidColor || b.color || "#94a3b8"};"></span>${b.label}</span>`
      )
      .join("");

    el.innerHTML =
      `<div class="vs-shell">` +
      `<div class="vs-video-row${singleCls}">${panes}</div>` +
      `<div class="vs-strip-footer">` +
      `<div class="vs-scrub-wrap" role="slider" aria-label="Video timeline" tabindex="0">` +
      `<div class="vs-phase-bar">${segsHtml}<span class="vs-phase-head" style="left:0%;"></span></div>` +
      `</div>` +
      `<div class="vs-controls">` +
      `<div class="vs-controls-left">` +
      `<button class="vs-btn" data-act="toggle" type="button">Pause</button>` +
      `<button class="vs-btn vs-btn-speed" data-act="speed" type="button" title="Playback speed">1x</button>` +
      `<div class="vs-legend">${legendHtml}</div>` +
      `</div>` +
      `<div class="vs-readout-wrap">` +
      `<span class="vs-active-pill" hidden></span>` +
      `<span class="vs-readout">0.0s</span>` +
      `</div>` +
      `</div>` +
      `</div>` +
      `</div>`;

    const videos = Array.from(el.querySelectorAll("video"));
    const lead = videos[0];
    const toggleBtn = el.querySelector('[data-act="toggle"]');
    const speedBtn = el.querySelector('[data-act="speed"]');
    const scrubWrap = el.querySelector(".vs-scrub-wrap");
    const bar = el.querySelector(".vs-phase-bar");
    const head = el.querySelector(".vs-phase-head");
    const fill = el.querySelector(".vs-phase-fill");
    const readout = el.querySelector(".vs-readout");
    const activePill = el.querySelector(".vs-active-pill");

    const speeds = [1, 0.5, 0.25];
    const initRate = spec.defaultRate && speeds.includes(spec.defaultRate) ? spec.defaultRate : 1;
    let speedIdx = speeds.indexOf(initRate);
    let dragging = false;
    let wasPlayingBeforeDrag = false;
    let rafId = null;

    if (initRate !== 1) {
      videos.forEach((v) => {
        v.playbackRate = initRate;
      });
      speedBtn.textContent = `${initRate}x`;
    }

    function findBand(step) {
      for (let i = 0; i < bands.length; i++) {
        const b = bands[i];
        if (step >= b.start && (step < b.end || (i === bands.length - 1 && step <= b.end))) {
          return b;
        }
      }
      return null;
    }

    function updateUI(frac) {
      const f = Math.max(0, Math.min(1, isFinite(frac) ? frac : 0));
      const pct = f * 100;
      head.style.left = `${pct}%`;
      if (fill) fill.style.width = `${pct}%`;

      if (nSteps && fps) {
        const step = Math.min(nSteps - 1, Math.round(f * (nSteps - 1)));
        const stepOffset = spec.stepOffset || 0;
        const b = findBand(step);
        if (b && b.label) {
          activePill.hidden = false;
          activePill.textContent = b.label;
          activePill.style.setProperty("--pill-color", b.solidColor || b.color || "#64748b");
        } else {
          activePill.hidden = true;
        }
        readout.textContent = `step ${step + stepOffset} / ${nSteps - 1 + stepOffset} · ${formatSec(step / fps)}`;
      } else if (lead && isFinite(lead.duration) && lead.duration > 0) {
        activePill.hidden = true;
        readout.textContent = `${formatSec(f * lead.duration)} / ${formatSec(lead.duration)}`;
      } else {
        activePill.hidden = true;
        readout.textContent = "0.0s";
      }
    }

    function seekFrac(frac) {
      const f = Math.max(0, Math.min(1, frac));
      videos.forEach((v) => {
        const dur = nSteps && fps ? (nSteps - 1) / fps : v.duration;
        if (isFinite(dur) && dur > 0) {
          const target = Math.min(dur, f * dur);
          if (Math.abs(v.currentTime - target) > 0.015) v.currentTime = target;
        }
      });
      updateUI(f);
    }

    function currentFrac() {
      if (!lead) return 0;
      if (nSteps && fps) {
        return Math.max(0, Math.min(1, (lead.currentTime * fps) / Math.max(1, nSteps - 1)));
      }
      if (isFinite(lead.duration) && lead.duration > 0) {
        return Math.max(0, Math.min(1, lead.currentTime / lead.duration));
      }
      return 0;
    }

    function tick() {
      if (!dragging && lead && !lead.paused) {
        updateUI(currentFrac());
      }
      if (lead && !lead.paused) {
        rafId = requestAnimationFrame(tick);
      } else {
        rafId = null;
      }
    }

    function startRaf() {
      if (!rafId) rafId = requestAnimationFrame(tick);
    }

    function togglePlay() {
      if (!lead) return;
      if (lead.paused) {
        videos.forEach((v) => v.play().catch(() => {}));
        toggleBtn.textContent = "Pause";
        startRaf();
      } else {
        videos.forEach((v) => v.pause());
        toggleBtn.textContent = "Play";
      }
    }

    toggleBtn.addEventListener("click", togglePlay);
    videos.forEach((v) => {
      v.addEventListener("click", togglePlay);
    });

    speedBtn.addEventListener("click", () => {
      speedIdx = (speedIdx + 1) % speeds.length;
      const rate = speeds[speedIdx];
      videos.forEach((v) => {
        v.playbackRate = rate;
      });
      speedBtn.textContent = `${rate}x`;
    });

    function fracFromClientX(clientX) {
      const rect = bar.getBoundingClientRect();
      return Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
    }

    scrubWrap.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      dragging = true;
      wasPlayingBeforeDrag = lead ? !lead.paused : false;
      videos.forEach((v) => v.pause());
      scrubWrap.setPointerCapture(e.pointerId);
      seekFrac(fracFromClientX(e.clientX));
    });

    scrubWrap.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      seekFrac(fracFromClientX(e.clientX));
    });

    function endDrag(e) {
      if (!dragging) return;
      dragging = false;
      if (scrubWrap.hasPointerCapture && scrubWrap.hasPointerCapture(e.pointerId)) {
        scrubWrap.releasePointerCapture(e.pointerId);
      }
      if (wasPlayingBeforeDrag) {
        videos.forEach((v) => v.play().catch(() => {}));
        toggleBtn.textContent = "Pause";
        startRaf();
      } else {
        toggleBtn.textContent = "Play";
      }
    }

    scrubWrap.addEventListener("pointerup", endDrag);
    scrubWrap.addEventListener("pointercancel", endDrag);

    scrubWrap.addEventListener("keydown", (e) => {
      const delta = nSteps ? 1 / Math.max(1, nSteps - 1) : 0.05;
      if (e.key === "ArrowRight") {
        e.preventDefault();
        seekFrac(currentFrac() + delta);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        seekFrac(currentFrac() - delta);
      } else if (e.key === " ") {
        e.preventDefault();
        togglePlay();
      }
    });

    if (lead) {
      lead.addEventListener("loadedmetadata", () => updateUI(currentFrac()));
      lead.addEventListener("play", () => {
        toggleBtn.textContent = "Pause";
        startRaf();
      });
      lead.addEventListener("pause", () => {
        if (!dragging) toggleBtn.textContent = "Play";
      });
      lead.addEventListener("timeupdate", () => {
        if (!dragging) updateUI(currentFrac());
      });
    }
    updateUI(0);
    startRaf();
  }

  function mountVideoGallery(el, spec, rootPrefix) {
    const auto = spec.autoplay ? " autoplay" : "";
    const cards = (spec.items || [])
      .map((it) => {
        const poster = it.poster ? ` poster="${joinPath(rootPrefix, it.poster)}"` : "";
        const badgeCls = it.status || "info";
        return (
          `<div class="vg-card">` +
          `<video muted playsinline loop${auto} controls preload="metadata"${poster} src="${joinPath(rootPrefix, it.src)}"></video>` +
          `<div class="vg-meta">` +
          `<span class="vg-badge ${badgeCls}">${it.badge || it.status || "Example"}</span>` +
          `<div class="vg-title">${it.title}</div>` +
          `<p class="vg-desc">${it.description || ""}</p>` +
          `</div></div>`
        );
      })
      .join("");
    el.innerHTML = `<div class="vg-grid">${cards}</div>`;
  }

  initInteractiveMedia();
})();
