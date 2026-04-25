"""
Layer D: Traceability Graph

Auto-generates a mapping: REQ-ID → Architecture → Design → Code → Test
No LLM needed. Built from the contract checks and test results.
"""

from dataclasses import dataclass

@dataclass
class TraceLink:
    req_id: str
    requirement_text: str
    architecture_ref: str
    design_ref: str
    code_ref: str
    test_ref: str
    status: str  # COMPLETE, PARTIAL, BROKEN

def build_traceability(contract_checks, test_results, requirements) -> list[TraceLink]:
    """Build traceability graph from all verification results."""
    links = []

    # Group checks by req_id
    contract_by_req = {}
    for c in contract_checks:
        contract_by_req.setdefault(c.req_id, []).append(c)

    test_by_req = {}
    for t in test_results:
        test_by_req.setdefault(t.req_id, []).append(t)

    # Build links
    req_map = {r.id: r for r in requirements}
    seen_reqs = set()

    for req_id in sorted(set(list(contract_by_req.keys()) + list(test_by_req.keys()))):
        if req_id in seen_reqs:
            continue
        seen_reqs.add(req_id)

        req = req_map.get(req_id)
        contracts = contract_by_req.get(req_id, [])
        tests = test_by_req.get(req_id, [])

        all_pass = (
            all(c.status == "PASS" for c in contracts) and
            all(t.status == "PASS" for t in tests)
        )
        any_pass = (
            any(c.status == "PASS" for c in contracts) or
            any(t.status == "PASS" for t in tests)
        )

        if all_pass:
            status = "COMPLETE"
        elif any_pass:
            status = "PARTIAL"
        else:
            status = "BROKEN"

        links.append(TraceLink(
            req_id=req_id,
            requirement_text=req.text[:60] if req else "N/A",
            architecture_ref=_get_arch_ref(req_id),
            design_ref=_get_design_ref(req_id),
            code_ref=_get_code_ref(contracts),
            test_ref=_get_test_ref(tests),
            status=status,
        ))

    return links


def _get_arch_ref(req_id: str) -> str:
    refs = {
        "REQ-AUTH": "§ Security Architecture — JWT auth",
        "REQ-AUTH-01": "§ Security Architecture — JWT auth",
        "REQ-AUTH-02": "§ Security Architecture — Token lifecycle",
        "REQ-TASK": "§ API Design — Task endpoints",
        "REQ-TASK-01": "§ API Design — POST /tasks",
        "REQ-TASK-02": "§ API Design — GET /tasks",
        "REQ-TASK-03": "§ API Design — GET /tasks/{id}",
        "REQ-TASK-04": "§ API Design — PUT /tasks/{id}",
        "REQ-TASK-05": "§ API Design — DELETE /tasks/{id}",
        "REQ-TASK-06": "§ Data Architecture — Task model",
        "REQ-RATE": "§ Components — Rate Limiter",
        "REQ-RATE-01": "§ Components — Rate Limiter",
        "REQ-RATE-02": "§ API Design — 429 response",
        "REQ-DB": "§ Data Architecture — PostgreSQL",
        "REQ-DB-01": "§ Data Architecture — Async engine",
        "REQ-DB-03": "§ Data Architecture — FK relationships",
        "REQ-LOG": "§ Components — Logging",
        "REQ-LOG-01": "§ Components — Structured logger",
    }
    return refs.get(req_id, "§ (not mapped)")


def _get_design_ref(req_id: str) -> str:
    refs = {
        "REQ-AUTH": "auth/service.py — JWT management",
        "REQ-AUTH-01": "auth/service.py — create_access_token()",
        "REQ-AUTH-02": "auth/service.py — ACCESS_TOKEN_EXPIRE_*",
        "REQ-TASK": "tasks/router.py — CRUD routes",
        "REQ-TASK-06": "db/models.py — Task model fields",
        "REQ-RATE": "middleware/rate_limiter.py — sliding window",
        "REQ-RATE-01": "middleware/rate_limiter.py",
        "REQ-RATE-02": "middleware/rate_limiter.py — 429 handler",
        "REQ-DB": "db/models.py + db/database.py",
        "REQ-DB-01": "db/database.py — async engine",
        "REQ-DB-03": "db/models.py — ForeignKey",
        "REQ-LOG": "core/logging.py — JSON logger",
    }
    return refs.get(req_id, "§ (not mapped)")


def _get_code_ref(contracts) -> str:
    if not contracts:
        return "❌ Not checked"
    passed = [c for c in contracts if c.status == "PASS"]
    failed = [c for c in contracts if c.status == "FAIL"]
    if not failed:
        return f"✅ {len(passed)} checks pass"
    return f"🔴 {len(failed)} failures: " + "; ".join(c.check_name for c in failed[:2])


def _get_test_ref(tests) -> str:
    if not tests:
        return "⏭️ No tests"
    passed = [t for t in tests if t.status == "PASS"]
    failed = [t for t in tests if t.status == "FAIL"]
    if not failed:
        return f"✅ {len(passed)} tests pass"
    return f"🔴 {len(failed)} failures: " + "; ".join(t.test_name for t in failed[:2])


def print_traceability(links: list[TraceLink]):
    """Print traceability graph."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║  TRACEABILITY GRAPH — REQ → Arch → Design → Code → Test ║")
    print("║  Every requirement tracked through the full pipeline     ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    complete = [l for l in links if l.status == "COMPLETE"]
    partial = [l for l in links if l.status == "PARTIAL"]
    broken = [l for l in links if l.status == "BROKEN"]

    for link in links:
        icon = {"COMPLETE": "✅", "PARTIAL": "⚠️", "BROKEN": "🔴"}[link.status]
        print(f"  {icon} {link.req_id}: {link.requirement_text}")
        print(f"     Architecture → {link.architecture_ref}")
        print(f"     Design       → {link.design_ref}")
        print(f"     Code         → {link.code_ref}")
        print(f"     Test         → {link.test_ref}")
        print()

    print(f"  {'─'*56}")
    print(f"  Complete: {len(complete)}  Partial: {len(partial)}  Broken: {len(broken)}")
    if broken:
        print(f"\n  🔴 {len(broken)} requirements have BROKEN traceability")
        print("  These are the exact gaps Srinivas needs to see.")
    print()

    return links
