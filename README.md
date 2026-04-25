# Contract-Gated Genesis Demo

**Purpose:** Demonstrate Rohith's Contract-Gated approach vs AttnRes for Srinivas Karri  
**Date:** April 2026  
**Stack:** Python 3 (no external dependencies, no LLM, fully deterministic)

---

## What This Demonstrates

A **side-by-side comparison** of two SDLC quality gate approaches running on the same pipeline:

| | AttnRes (Current Prototype) | Contract-Gated (Proposed) |
|---|---|---|
| **Signal** | Cosine similarity score (0.0–1.0) | PASS / FAIL per requirement |
| **Judge** | LLM-as-scorer (non-deterministic) | Deterministic checks (regex, AST, diff) |
| **Output** | "Alignment: 0.68 ⚠️" | "REQ-AUTH-02: FAIL — JWT expiry is 7d, should be 24h" |
| **Fix** | Regenerate entire stage | Targeted patch — fix one specific thing |
| **Traceability** | Implicit (embedding space) | Explicit (REQ-ID → code line → test) |

### The Core Insight

**AttnRes tells you THAT something drifted.**  
**Contract-Gated tells you WHAT drifted and HOW to fix it.**

---

## How to Run

```bash
# Clone the repo
git clone https://github.com/rohithbollineni-aicoe/contract-gated-genesis-demo.git
cd contract-gated-genesis-demo

# Run the demo (no dependencies needed — pure Python)
python3 run.py
```

**That's it.** No API keys. No pip install. No LLM calls.

---

## What the Demo Shows

The demo uses a **TaskFlow API** (task management system with JWT auth, rate limiting, PostgreSQL) as the sample project. The code has **4 intentional bugs** that the Contract-Gated approach catches:

| # | Bug | AttnRes Detects? | Contract-Gated Detects? |
|---|-----|-------------------|-------------------------|
| 1 | JWT expiry = 7 days (should be 24h) | ❌ "score: 0.201" | ✅ "REQ-AUTH-02: FAIL — 7d vs 24h" |
| 2 | `due_date` column missing from Task model | ❌ "score: 0.214" | ✅ "REQ-TASK-06: FAIL — Column missing" |
| 3 | No rate limiter middleware | ❌ "score: 0.355" | ✅ "REQ-RATE-01: FAIL — File missing" |
| 4 | No structured logging module | ❌ "score: 0.316" | ✅ "REQ-LOG-01: FAIL — Module missing" |

---

## Demo Flow

The demo runs 5 layers in sequence:

### Layer A: Requirement Extractor
Parses the problem statement into **23 structured REQ-IDs** with categories and keywords.  
No LLM needed — regex + keyword extraction.

### Layer B: AttnRes Scoring (Simulated)
Runs cosine similarity between each stage artifact and the problem statement.  
Shows scores like `0.316 🔴 BLOCK` but **can't explain WHY**.

### Layer C: Contract Verification
Runs **17 deterministic checks** against the code:
- API endpoint diff (design vs code routes)
- Schema field diff (design vs code models)
- Import coverage (required modules exist?)
- Configuration checks (JWT expiry value, etc.)

Result: **8 PASS, 9 FAIL** — each failure with exact explanation.

### Layer D: Test-as-Ground-Truth
Generates **16 acceptance tests FROM requirements** (not from code):
- `test_jwt_expiry_24_hours` → FAIL (7d vs 24h)
- `test_rate_limiter_exists` → FAIL (file missing)
- `test_structured_logging` → FAIL (module missing)

Result: **13 PASS, 3 FAIL** — each failure maps to a specific REQ-ID.

### Layer E: Traceability Graph
Auto-generates the full mapping:

```
REQ-AUTH-02 → Architecture §3.2 → Design auth/service.py → Code: FAIL → Test: FAIL
REQ-RATE-01 → Architecture §4.1 → Design middleware/ → Code: FAIL → Test: FAIL
```

Result: **6 Complete, 1 Partial, 4 Broken** — exact traceability.

---

## File Structure

```
contract-gated-genesis-demo/
├── run.py                    ← Main entry point (run this)
├── requirement_extractor.py  ← Layer A: Problem → REQ-IDs
├── attnres_simulator.py      ← Layer B: Cosine similarity scoring
├── contract_verifier.py      ← Layer C: Deterministic checks
├── test_ground_truth.py      ← Layer D: Tests from requirements
├── traceability.py           ← Layer E: REQ → Code traceability
├── sample_artifacts/         ← Pre-built pipeline artifacts
│   ├── problem_statement.md  ← TaskFlow API requirements
│   ├── vision.md
│   ├── requirements.md       ← 23 structured requirements
│   ├── architecture.md
│   ├── design.md
│   ├── code/                 ← Code with 4 intentional gaps
│   │   ├── main.py
│   │   ├── auth/service.py   ← JWT expiry bug (7d vs 24h)
│   │   ├── db/models.py      ← Missing due_date column
│   │   └── tasks/router.py
│   └── tests/
└── README.md
```

---

## Key Takeaway

```
AttnRes:    "The code drifted from requirements"  →  But WHAT is missing?
Contracts:  "JWT expiry is 7d, should be 24h"     →  Fix THIS specific thing.
```

Both approaches are complementary:
- **AttnRes** = cheap early-warning smoke test (keep it)
- **Contract-Gated** = precise, actionable quality gate (add it)

---

## Next Steps (For Discussion)

1. Integrate Contract-Gated layer into Genesis pipeline alongside AttnRes
2. Build real contract extractors for Genesis artifacts (not just this demo)
3. Connect to the AttnRes SQLite artifact store for unified reporting
4. Add targeted patching (fix one section, not regenerate whole document)

---

*Prepared by Rohith Bollineni for review with Srinivas Karri, AICoE.*
