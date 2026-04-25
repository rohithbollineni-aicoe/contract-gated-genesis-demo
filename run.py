#!/usr/bin/env python3
"""
Contract-Gated Genesis Demo
============================

Side-by-side comparison of:
1. AttnRes (Srinivas's approach) — cosine similarity scoring
2. Contract-Gated (Rohith's approach) — deterministic verification

Run: python3 run.py
"""

import os
import sys

# Add parent to path
sys.path.insert(0, os.path.dirname(__file__))

from requirement_extractor import extract_requirements, print_requirements
from attnres_simulator import run_attnres_scoring, print_attnres_report
from contract_verifier import verify_all, print_contract_report
from test_ground_truth import generate_and_verify, print_test_report
from traceability import build_traceability, print_traceability

SAMPLE_DIR = os.path.join(os.path.dirname(__file__), "sample_artifacts")

def load_file(name: str) -> str:
    path = os.path.join(SAMPLE_DIR, name)
    if os.path.exists(path):
        with open(path) as f:
            return f.read()
    return ""

def main():
    print("=" * 62)
    print("  CONTRACT-GATED GENESIS DEMO")
    print("  For: Srinivas Karri — from Rohith Bollineni")
    print("  Date: April 2026")
    print("=" * 62)

    # Load artifacts
    problem = load_file("problem_statement.md")
    requirements_text = load_file("requirements.md")
    design = load_file("design.md")
    code_dir = os.path.join(SAMPLE_DIR, "code")

    artifacts = {
        "requirements": requirements_text,
        "architecture": load_file("architecture.md"),
        "design": design,
        "code": _load_code_dir(code_dir),
    }

    # ── Step 1: Requirement Extraction ─────────────────────────
    reqs = extract_requirements(problem, requirements_text)
    print_requirements(reqs)

    # ── Step 2: AttnRes Scoring (Srinivas's approach) ──────────
    attnres_results = run_attnres_scoring(problem, artifacts)
    print_attnres_report(attnres_results)

    # ── Step 3: Contract Verification (Rohith's approach) ──────
    contract_checks = verify_all(code_dir, design, reqs)
    print_contract_report(contract_checks)

    # ── Step 4: Test-as-Ground-Truth ───────────────────────────
    test_results = generate_and_verify(code_dir, reqs)
    print_test_report(test_results)

    # ── Step 5: Traceability Graph ─────────────────────────────
    trace_links = build_traceability(contract_checks, test_results, reqs)
    print_traceability(trace_links)

    # ── Final Comparison ───────────────────────────────────────
    print_comparison(attnres_results, contract_checks, test_results)

    print("\n" + "=" * 62)
    print("  END OF DEMO")
    print("=" * 62)


def print_comparison(attnres, contracts, tests):
    """Print the key comparison."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║  FINAL COMPARISON — What Each Approach Tells You        ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    print("  ATTENTION RESIDUALS (Srinivas):")
    print("  ─────────────────────────────")
    for stage, r in attnres.items():
        print(f"    {stage:<15} → score: {r['score']:.3f}  {r['status']}")
    print()
    print("    Verdict: \"Some stages drifted. Regenerate them.\"")
    print("    Question: \"But WHAT exactly is missing?\"")
    print("    Answer: ¯\\_(ツ)_/¯\n")

    print("  CONTRACT-GATED (Rohith):")
    print("  ───────────────────────")
    failed_contracts = [c for c in contracts if c.status == "FAIL"]
    failed_tests = [t for t in tests if t.status == "FAIL"]

    print(f"    Contract checks: {len([c for c in contracts if c.status == 'PASS'])}/{len(contracts)} PASS, {len(failed_contracts)} FAIL")
    print(f"    Acceptance tests: {len([t for t in tests if t.status == 'PASS'])}/{len(tests)} PASS, {len(failed_tests)} FAIL")
    print()
    print("    Verdict: \"Here are the EXACT failures:\"")
    for c in failed_contracts:
        print(f"      🔴 {c.req_id}: {c.detail}")
    for t in failed_tests:
        print(f"      🔴 {t.req_id}: {t.detail}")
    print()
    print("    Question: \"What needs to change?\"")
    print("    Answer: Fix these 4 specific things:")
    print("      1. Set ACCESS_TOKEN_EXPIRE_DAYS = 1 (not 7)")
    print("      2. Add due_date column to Task model")
    print("      3. Create middleware/rate_limiter.py")
    print("      4. Create core/logging.py")
    print()
    print("  ─────────────────────────────────────────────────────")
    print("  AttnRes: \"The code drifted from requirements\" (WHAT drifted?)")
    print("  Contracts: \"JWT expiry is 7d, should be 24h. Fix it.\" (EXACT)")
    print("  ─────────────────────────────────────────────────────\n")


def _load_code_dir(code_dir: str) -> str:
    """Load all code files into a single string for scoring."""
    parts = []
    for root, _, files in os.walk(code_dir):
        for f in files:
            if f.endswith('.py'):
                path = os.path.join(root, f)
                with open(path) as fh:
                    rel = os.path.relpath(path, code_dir)
                    parts.append(f"# {rel}\n{fh.read()}")
    return "\n\n".join(parts)


if __name__ == "__main__":
    main()
