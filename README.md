# Contract-Gated Genesis Demo

**For:** Srinivas Karri — to demonstrate Rohith's Contract-Gated approach vs AttnRes  
**Date:** April 2026  
**Stack:** Python 3, no external LLM dependencies (fully deterministic demo)

## What This Shows

A side-by-side comparison of two quality gate approaches on the same SDLC pipeline:

| | AttnRes (Current) | Contract-Gated (Proposed) |
|---|---|---|
| **Signal** | Cosine similarity (0.0–1.0) | PASS / FAIL per requirement |
| **Judge** | LLM-as-scorer (non-deterministic) | Deterministic checks (regex, AST, diff) |
| **Output** | "Alignment: 0.68 ⚠️" | "REQ-AUTH: PASS, REQ-RATE: FAIL — missing rate limiter" |
| **Fix** | Regenerate entire stage | Targeted patch — add one section |
| **Traceability** | Implicit (embedding space) | Explicit (REQ-ID → code line) |

## Quick Start

```bash
cd demo
python3 run.py
```

No API keys needed. No LLM calls. Pure Python.

## Demo Flow

1. **Input:** Problem statement (task management API with JWT, rate limiting, PostgreSQL)
2. **Layer 0 — Requirement Extractor:** Parses problem → structured REQ-IDs
3. **AttnRes Path:** Embedding-based cosine similarity scoring (simulated)
4. **Contract-Gated Path:**
   - API endpoint diff (Design vs Code)
   - Schema field diff
   - Import coverage check
   - Test-as-ground-truth
5. **Output:** Side-by-side comparison report + traceability graph

## Files

```
demo/
├── run.py                    ← Main entry point
├── requirement_extractor.py  ← Layer A: Problem → REQ-IDs
├── attnres_simulator.py      ← Simulated AttnRes scoring
├── contract_verifier.py      ← Layer B: Deterministic checks
├── test_ground_truth.py      ← Layer C: Tests from requirements
├── traceability.py           ← Layer D: REQ → code mapping
├── sample_artifacts/         ← Pre-built pipeline artifacts
│   ├── problem_statement.md
│   ├── vision.md
│   ├── requirements.md
│   ├── architecture.md
│   ├── design.md
│   ├── code/                 ← Generated code (with intentional gaps)
│   └── tests/
└── report.py                 ← Comparison report generator
```
