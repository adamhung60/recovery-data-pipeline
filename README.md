# Recovery Data Pipeline — Technical Reference

A self-contained, multi-page technical documentation website explaining the end-to-end simulation pipeline for generating disturbance-recovery manipulation data.

## Local Build & Preview

Zero third-party build dependencies are required (Python 3.10+ standard library only):

```bash
python3 scripts/build.py
python3 -m http.server 8080 --directory dist
```

Then open `http://localhost:8080`.

## Structure

- `content/` — Clean Markdown pages with semantic directives for equations, diagrams, pseudocode, and synchronized video-timeline players.
- `static/` — Design system CSS and vanilla JS (theme toggle, scrollspy TOC, instant client-side search, interactive synchronized video-timeline player).
- `assets/` — Custom SVG diagrams, empirical plots, high-resolution simulation videos, and synchronized telemetry JSON files.
- `scripts/build.py` — Zero-dependency static site builder compiling everything into `dist/`.
- `site.json` — Navigation hierarchy and site configuration.
