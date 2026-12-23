# Recovery & Diverse Data

A concise, plain-English website documenting our recovery data pipeline, diverse demonstration pipeline, how they combine, and our early policy results across four manipulation tasks.

## Structure

1. **Project Summary** — Motivation, objectives, and benchmark overview.
2. **Recovery Pipeline** — Overview + video examples, followed by one continuous Method page.
3. **Diverse Demo Pipeline** — Overview + branching overlay videos, followed by one continuous Method page.
4. **Combining Both** — Dedicated page explaining Diverse Demos + Recovery composition with overlay videos.
5. **Experiment Results** — Early in-distribution success rate comparison with versus without recovery data.

## Local Build & Preview

```bash
python3 scripts/build.py
python3 -m http.server 8080 --directory dist
```

Then open `http://localhost:8080`.
