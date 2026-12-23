# Recovery & Diverse Data Pipelines

A self-contained, multi-page plain-English website documenting our manipulation data pipelines and controlled experiment results across four contact-rich MuJoCo tasks.

## Sections

1. **Project Summary** — Motivation, objectives, and benchmark overview.
2. **Recovery Pipeline** — Five-step method for generating, filtering, trimming, and packing recovery demonstrations, with slow-motion video examples.
3. **Diverse Demo Pipeline** — Four-step physics-segmented method (`Black-Box v4`) for generating human-like demonstrations and combining them with recovery, with branching overlay videos.
4. **Experiment Results** — Early single-scene in-distribution success rate comparison with versus without recovery data (with placeholders for upcoming full-DR and diverse-data campaigns).
5. **Benchmark Tasks** — Concise reference cards for Round Peg-in-Hole, Planar Push-to-Zone, Hex Nut Threading, and LEAP Dexterous Peg-in-Hole.

## Local Build & Preview

Zero third-party build dependencies are required (Python 3.10+ standard library only):

```bash
python3 scripts/build.py
python3 -m http.server 8080 --directory dist
```

Then open `http://localhost:8080`.
