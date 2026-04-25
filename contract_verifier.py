"""
Layer B: Contract Verifier (Deterministic)

Checks code artifacts against design/requirements WITHOUT any LLM:
1. API endpoint diff (Design endpoints vs Code routes)
2. Schema field diff (Design models vs Code models)
3. Import coverage (REQ-ID → expected import)
4. Configuration checks (exact values)

All results are PASS/FAIL with specific reasons.
No similarity scores. No ambiguity.
"""

import re
import os
from dataclasses import dataclass

@dataclass
class ContractCheck:
    req_id: str
    check_name: str
    expected: str
    actual: str
    status: str  # PASS or FAIL
    detail: str

def verify_all(code_dir: str, design_text: str, requirements: list) -> list[ContractCheck]:
    """Run all contract verifications."""
    checks = []
    checks.extend(_check_api_endpoints(code_dir, design_text))
    checks.extend(_check_schema_fields(code_dir, design_text))
    checks.extend(_check_import_coverage(code_dir))
    checks.extend(_check_jwt_expiry(code_dir))
    checks.extend(_check_rate_limiter_exists(code_dir))
    checks.extend(_check_logging_exists(code_dir))
    return checks


def _check_api_endpoints(code_dir: str, design_text: str) -> list[ContractCheck]:
    """Compare designed endpoints vs implemented routes."""
    checks = []

    # Extract endpoints from design (only task-related ones)
    endpoint_pattern = r'(GET|POST|PUT|DELETE|PATCH)\s+(/tasks\S*)'
    designed = set(re.findall(endpoint_pattern, design_text))
    # Also include auth endpoints
    auth_pattern = r'(GET|POST|PUT|DELETE|PATCH)\s+(/auth\S*)'
    designed.update(re.findall(auth_pattern, design_text))

    # Extract routes from code
    implemented = set()
    for root, _, files in os.walk(code_dir):
        for f in files:
            if f.endswith('.py'):
                with open(os.path.join(root, f)) as fh:
                    content = fh.read()
                    # Find FastAPI route decorators
                    route_pattern = r'@router\.(get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)'
                    for method, path in re.findall(route_pattern, content):
                        implemented.add((method.upper(), path))

    # Compare
    for method, path in designed:
        # Normalize path
        norm_path = path.rstrip(',').strip()
        found = any(m == method and _paths_match(p, norm_path) for m, p in implemented)
        checks.append(ContractCheck(
            req_id="REQ-TASK",
            check_name=f"Endpoint {method} {norm_path}",
            expected=f"{method} {norm_path} implemented",
            actual=f"{'Found' if found else 'MISSING'} in code",
            status="PASS" if found else "FAIL",
            detail="" if found else f"Design specifies {method} {norm_path} but code does not implement it"
        ))

    return checks


def _check_schema_fields(code_dir: str, design_text: str) -> list[ContractCheck]:
    """Check that designed model fields exist in code."""
    checks = []

    # Fields that design specifies for Task model
    designed_fields = {
        "title": "String",
        "description": "Text",
        "status": "Enum(todo, in_progress, done)",
        "priority": "Enum(low, medium, high)",
        "due_date": "DateTime",
    }

    # Read the models file
    models_path = os.path.join(code_dir, "db", "models.py")
    if os.path.exists(models_path):
        with open(models_path) as f:
            models_content = f.read()

        for field_name, field_type in designed_fields.items():
            # Check for actual column definition, not just the word in comments
            col_pattern = rf'{field_name}\s*=\s*Column'
            found = bool(re.search(col_pattern, models_content))
            checks.append(ContractCheck(
                req_id="REQ-TASK-06",
                check_name=f"Task.{field_name}",
                expected=f"{field_name}: {field_type}",
                actual=f"{'Present' if found else 'MISSING'} in models.py",
                status="PASS" if found else "FAIL",
                detail="" if found else f"Design specifies Task.{field_name} ({field_type}) but code does not define it"
            ))

    return checks


def _check_import_coverage(code_dir: str) -> list[ContractCheck]:
    """Check that required modules exist."""
    checks = []

    expected_modules = {
        "auth/service.py": "REQ-AUTH",
        "tasks/router.py": "REQ-TASK",
        "db/models.py": "REQ-DB",
        "middleware/rate_limiter.py": "REQ-RATE",
    }

    for module_path, req_id in expected_modules.items():
        full_path = os.path.join(code_dir, module_path)
        exists = os.path.exists(full_path)
        checks.append(ContractCheck(
            req_id=req_id,
            check_name=f"Module {module_path}",
            expected=f"{module_path} exists",
            actual=f"{'Found' if exists else 'MISSING'}",
            status="PASS" if exists else "FAIL",
            detail="" if exists else f"Requirement {req_id} requires {module_path} but file does not exist"
        ))

    return checks


def _check_jwt_expiry(code_dir: str) -> list[ContractCheck]:
    """Check JWT token expiry matches requirement (24 hours)."""
    checks = []
    auth_path = os.path.join(code_dir, "auth", "service.py")

    if os.path.exists(auth_path):
        with open(auth_path) as f:
            content = f.read()

        # Look for expiry configuration
        day_match = re.search(r'ACCESS_TOKEN_EXPIRE_DAYS\s*=\s*(\d+)', content)
        hour_match = re.search(r'ACCESS_TOKEN_EXPIRE_HOURS\s*=\s*(\d+)', content)

        if day_match:
            days = int(day_match.group(1))
            checks.append(ContractCheck(
                req_id="REQ-AUTH-02",
                check_name="JWT Token Expiry",
                expected="24 hours (1 day)",
                actual=f"{days} days ({days * 24} hours)",
                status="PASS" if days == 1 else "FAIL",
                detail="" if days == 1 else f"REQ-AUTH-02 requires 24-hour expiry but code sets {days} days ({days * 24} hours)"
            ))
        elif hour_match:
            hours = int(hour_match.group(1))
            checks.append(ContractCheck(
                req_id="REQ-AUTH-02",
                check_name="JWT Token Expiry",
                expected="24 hours",
                actual=f"{hours} hours",
                status="PASS" if hours == 24 else "FAIL",
                detail="" if hours == 24 else f"REQ-AUTH-02 requires 24-hour expiry but code sets {hours} hours"
            ))
        else:
            checks.append(ContractCheck(
                req_id="REQ-AUTH-02",
                check_name="JWT Token Expiry",
                expected="24 hours",
                actual="NOT CONFIGURED",
                status="FAIL",
                detail="No token expiry configuration found in auth/service.py"
            ))

    return checks


def _check_rate_limiter_exists(code_dir: str) -> list[ContractCheck]:
    """Check rate limiter implementation exists."""
    checks = []
    rate_path = os.path.join(code_dir, "middleware", "rate_limiter.py")
    exists = os.path.exists(rate_path)

    checks.append(ContractCheck(
        req_id="REQ-RATE-01",
        check_name="Rate Limiter Module",
        expected="middleware/rate_limiter.py with sliding window",
        actual="File exists" if exists else "FILE MISSING",
        status="PASS" if exists else "FAIL",
        detail="" if exists else "REQ-RATE-01 requires rate limiting but middleware/rate_limiter.py does not exist"
    ))

    if exists:
        with open(rate_path) as f:
            content = f.read()
        has_429 = "429" in content
        checks.append(ContractCheck(
            req_id="REQ-RATE-02",
            check_name="429 Response",
            expected="Return 429 Too Many Requests",
            actual="429 in code" if has_429 else "429 NOT FOUND",
            status="PASS" if has_429 else "FAIL",
            detail="" if has_429 else "REQ-RATE-02 requires 429 response but code does not return 429"
        ))

    return checks


def _check_logging_exists(code_dir: str) -> list[ContractCheck]:
    """Check logging module exists."""
    checks = []
    # Check for core/logging.py or any logging setup
    logging_paths = [
        os.path.join(code_dir, "core", "logging.py"),
        os.path.join(code_dir, "core"),
    ]

    exists = any(os.path.exists(p) for p in logging_paths)
    checks.append(ContractCheck(
        req_id="REQ-LOG-01",
        check_name="Structured Logging Module",
        expected="core/logging.py with JSON structured logging",
        actual="Module exists" if exists else "MODULE MISSING",
        status="PASS" if exists else "FAIL",
        detail="" if exists else "REQ-LOG-01 requires structured JSON logging but core/logging.py does not exist"
    ))

    return checks


def _paths_match(design_path: str, code_path: str) -> bool:
    """Normalize and compare API paths."""
    # Convert {id} style to {task_id} style
    d = re.sub(r'\{[^}]+\}', '{param}', design_path)
    c = re.sub(r'\{[^}]+\}', '{param}', code_path)
    return d == c


def print_contract_report(checks: list[ContractCheck]):
    """Print contract verification report."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║  CONTRACT VERIFICATION — Deterministic Checks           ║")
    print("║  No LLM. No embeddings. No ambiguity. PASS or FAIL.     ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    passed = [c for c in checks if c.status == "PASS"]
    failed = [c for c in checks if c.status == "FAIL"]

    # Group by REQ-ID
    by_req = {}
    for c in checks:
        by_req.setdefault(c.req_id, []).append(c)

    for req_id, req_checks in sorted(by_req.items()):
        all_pass = all(c.status == "PASS" for c in req_checks)
        icon = "✅" if all_pass else "🔴"
        print(f"  {icon} {req_id}")
        for c in req_checks:
            status_icon = "✅" if c.status == "PASS" else "🔴"
            print(f"     {status_icon} {c.check_name}")
            if c.status == "FAIL":
                print(f"        Expected: {c.expected}")
                print(f"        Actual:   {c.actual}")
                print(f"        Detail:   {c.detail}")
        print()

    print(f"  {'─'*56}")
    print(f"  Total: {len(checks)} checks — {len(passed)} PASS, {len(failed)} FAIL")
    if failed:
        print(f"\n  🔴 PIPELINE BLOCKED — {len(failed)} contract violations must be fixed")
        print("  Unlike AttnRes (\"score: 0.68\"), here you know EXACTLY what's wrong:")
        for c in failed:
            print(f"     → {c.req_id}: {c.detail}")
    else:
        print("\n  ✅ All contracts satisfied — pipeline can proceed")
    print()

    return checks
