"""
AttnRes Simulator — Simulated Cosine Similarity Scoring

This simulates what Srinivas's AttnRes prototype does:
- Uses sentence embeddings (all-MiniLM-L6-v2) for cosine similarity
- Scores each stage against the problem statement
- Reports alignment as a float 0.0–1.0

In the real prototype, LLM calls generate the artifacts.
Here we use pre-built artifacts to focus on the SCORING comparison.
"""

import math
import re
from collections import Counter

def tokenize(text: str) -> list[str]:
    """Simple word tokenizer."""
    return re.findall(r'\b[a-z]+\b', text.lower())

def cosine_similarity(text_a: str, text_b: str) -> float:
    """
    Simulate embedding-based cosine similarity.
    Uses word overlap as a proxy for semantic similarity.
    (Real AttnRes uses all-MiniLM-L6-v2 sentence embeddings)
    """
    words_a = Counter(tokenize(text_a))
    words_b = Counter(tokenize(text_b))

    if not words_a or not words_b:
        return 0.0

    # Cosine similarity of word frequency vectors
    common = set(words_a.keys()) & set(words_b.keys())
    dot = sum(words_a[w] * words_b[w] for w in common)
    mag_a = math.sqrt(sum(v**2 for v in words_a.values()))
    mag_b = math.sqrt(sum(v**2 for v in words_b.values()))

    if mag_a == 0 or mag_b == 0:
        return 0.0

    return dot / (mag_a * mag_b)


# Thresholds matching Srinivas's prototype
THRESHOLDS = {
    "requirements": 0.90,
    "architecture": 0.70,
    "design": 0.65,
    "code": 0.60,
    "tests": 0.70,
}

STAGE_ORDER = ["requirements", "architecture", "design", "code", "tests"]

def run_attnres_scoring(problem: str, artifacts: dict) -> dict:
    """Run AttnRes-style scoring on all stages."""
    results = {}

    for stage in STAGE_ORDER:
        if stage not in artifacts:
            continue

        # Score against problem statement
        score = cosine_similarity(problem, artifacts[stage])
        threshold = THRESHOLDS.get(stage, 0.70)
        drift = score < threshold

        results[stage] = {
            "score": round(score, 3),
            "threshold": threshold,
            "drift_detected": drift,
            "status": "🔴 BLOCK" if drift else "✅ PASS",
        }

    return results


def print_attnres_report(results: dict):
    """Print AttnRes scoring report."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║  ATTENTION RESIDUALS — Cosine Similarity Scoring        ║")
    print("║  (Simulated — real version uses all-MiniLM-L6-v2)       ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    print(f"  {'STAGE':<15} {'SCORE':>8} {'THRESHOLD':>10} {'STATUS':<12} {'NOTE'}")
    print(f"  {'─'*15} {'─'*8} {'─'*10} {'─'*12} {'─'*30}")

    all_pass = True
    for stage, r in results.items():
        note = ""
        if r["drift_detected"]:
            all_pass = False
            gap = r["threshold"] - r["score"]
            note = f"⚠️ drift {gap:.2f} below threshold"
        else:
            margin = r["score"] - r["threshold"]
            note = f"margin +{margin:.2f}"

        print(f"  {stage:<15} {r['score']:>8.3f} {r['threshold']:>10.2f} {r['status']:<12} {note}")

    print()
    if all_pass:
        print("  ✅ All stages pass AttnRes alignment checks")
    else:
        failing = [s for s, r in results.items() if r["drift_detected"]]
        print(f"  🔴 Drift detected in: {', '.join(failing)}")
        print("  ⚠️  AttnRes says: \"regenerate these stages\"")
        print("  ❓ But WHY did they drift? AttnRes can't tell you exactly what's missing.")

    print()
    return results
