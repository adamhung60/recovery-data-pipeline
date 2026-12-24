# Recovery & Diverse Data

A concise, plain-English website documenting our recovery data pipeline, diverse demonstration pipeline, and how they combine across four manipulation tasks.

## Structure

1. **Project Summary** — Motivation, objectives, and benchmark overview.
2. **Recovery Pipeline** — Overview + full-width scrubbable videos, followed by one continuous Method page.
3. **Diverse Demo Pipeline** — Overview + full-width branching overlay videos, followed by one continuous Method page.
4. **Combining Both** — Dedicated page explaining Diverse Demos + Recovery composition with overlay videos.
5. **Results** — Minimal in-distribution 3-task learning curves and upcoming real-world sim-to-real finetuning setup.

## Local Build & Preview

```bash
python3 scripts/build.py
python3 -m http.server 8080 --directory dist
```

Then open `http://localhost:8080`.
