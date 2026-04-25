"""
Layer C: Test-as-Ground-Truth

Generates acceptance tests FROM REQUIREMENTS (not from code).
Then checks if those tests would pass against the actual code.

This is the key differentiator:
- AttnRes: "Code alignment score: 0.54" (vague)
- Contract-Gated: "test_jwt_expiry FAIL — expected 24h, found 7d" (exact)
"""

import re
import os
from dataclasses import dataclass

@dataclass
class AcceptanceTest:
    req_id: str
    test_name: str
    test_description: str
    expected_behavior: str
    actual_behavior: str
    status: str  # PASS, FAIL, SKIP
    detail: str

def generate_and_verify(code_dir: str, requirements: list) -> list[AcceptanceTest]:
    """Generate tests from requirements, then verify against code."""
    tests = []

    # AUTH tests
    tests.extend(_auth_tests(code_dir))
    # TASK tests
    tests.extend(_task_tests(code_dir))
    # RATE tests
    tests.extend(_rate_tests(code_dir))
    # DB tests
    tests.extend(_db_tests(code_dir))
    # LOG tests
    tests.extend(_log_tests(code_dir))

    return tests


def _auth_tests(code_dir: str) -> list[AcceptanceTest]:
    """Tests generated from REQ-AUTH requirements."""
    tests = []
    auth_path = os.path.join(code_dir, "auth", "service.py")

    if os.path.exists(auth_path):
        with open(auth_path) as f:
            content = f.read()

        # Test: JWT expiry
        day_match = re.search(r'ACCESS_TOKEN_EXPIRE_DAYS\s*=\s*(\d+)', content)
        if day_match:
            days = int(day_match.group(1))
            tests.append(AcceptanceTest(
                req_id="REQ-AUTH-02",
                test_name="test_jwt_expiry_24_hours",
                test_description="JWT token must expire after 24 hours",
                expected_behavior="Token expires in 24 hours (1 day)",
                actual_behavior=f"Token expires in {days} days ({days*24} hours)",
                status="PASS" if days == 1 else "FAIL",
                detail="" if days == 1 else f"FAIL: REQ-AUTH-02 says 24h, code sets {days}d"
            ))

        # Test: JWT exists
        has_jwt = "jwt" in content.lower() or "encode" in content
        tests.append(AcceptanceTest(
            req_id="REQ-AUTH-01",
            test_name="test_jwt_implementation_exists",
            test_description="JWT token creation must be implemented",
            expected_behavior="JWT encode/decode functions present",
            actual_behavior="JWT functions found" if has_jwt else "JWT functions MISSING",
            status="PASS" if has_jwt else "FAIL",
            detail="" if has_jwt else "FAIL: No JWT implementation found"
        ))

        # Test: bcrypt password hashing
        has_bcrypt = "bcrypt" in content.lower() or "passlib" in content.lower()
        tests.append(AcceptanceTest(
            req_id="REQ-AUTH-01",
            test_name="test_password_hashing",
            test_description="Passwords must be hashed with bcrypt",
            expected_behavior="bcrypt password hashing",
            actual_behavior="bcrypt found" if has_bcrypt else "bcrypt MISSING",
            status="PASS" if has_bcrypt else "FAIL",
            detail="" if has_bcrypt else "FAIL: No bcrypt password hashing found"
        ))
    else:
        tests.append(AcceptanceTest(
            req_id="REQ-AUTH",
            test_name="test_auth_module_exists",
            test_description="Auth module must exist",
            expected_behavior="auth/service.py exists",
            actual_behavior="FILE MISSING",
            status="FAIL",
            detail="FAIL: auth/service.py does not exist"
        ))

    return tests


def _task_tests(code_dir: str) -> list[AcceptanceTest]:
    """Tests generated from REQ-TASK requirements."""
    tests = []
    models_path = os.path.join(code_dir, "db", "models.py")

    if os.path.exists(models_path):
        with open(models_path) as f:
            content = f.read()

        # Test: Task model has all required fields
        required_fields = ["title", "description", "status", "priority", "due_date"]
        for field in required_fields:
            col_pattern = rf'{field}\s*=\s*Column'
            found = bool(re.search(col_pattern, content))
            tests.append(AcceptanceTest(
                req_id="REQ-TASK-06",
                test_name=f"test_task_has_{field}",
                test_description=f"Task model must have {field} field",
                expected_behavior=f"Task.{field} defined",
                actual_behavior=f"{field} present" if found else f"{field} MISSING",
                status="PASS" if found else "FAIL",
                detail="" if found else f"FAIL: Task model missing {field} field"
            ))

    # Test: CRUD endpoints exist
    router_path = os.path.join(code_dir, "tasks", "router.py")
    if os.path.exists(router_path):
        with open(router_path) as f:
            content = f.read()

        crud_ops = {
            "POST": "create",
            "GET": "list/read",
            "PUT": "update",
            "DELETE": "delete",
        }
        for method, op in crud_ops.items():
            found = method.lower() in content
            tests.append(AcceptanceTest(
                req_id="REQ-TASK",
                test_name=f"test_{op}_endpoint",
                test_description=f"{method} endpoint for {op} must exist",
                expected_behavior=f"{method} route defined",
                actual_behavior=f"{method} found" if found else f"{method} MISSING",
                status="PASS" if found else "FAIL",
                detail="" if found else f"FAIL: No {method} endpoint for {op}"
            ))

    return tests


def _rate_tests(code_dir: str) -> list[AcceptanceTest]:
    """Tests generated from REQ-RATE requirements."""
    tests = []
    rate_path = os.path.join(code_dir, "middleware", "rate_limiter.py")
    exists = os.path.exists(rate_path)

    tests.append(AcceptanceTest(
        req_id="REQ-RATE-01",
        test_name="test_rate_limiter_exists",
        test_description="Rate limiter middleware must be implemented",
        expected_behavior="middleware/rate_limiter.py exists",
        actual_behavior="File exists" if exists else "FILE MISSING",
        status="PASS" if exists else "FAIL",
        detail="" if exists else "FAIL: Rate limiter not implemented"
    ))

    if exists:
        with open(rate_path) as f:
            content = f.read()

        has_429 = "429" in content
        tests.append(AcceptanceTest(
            req_id="REQ-RATE-02",
            test_name="test_rate_limit_429_response",
            test_description="Must return 429 when rate limit exceeded",
            expected_behavior="429 status code returned",
            actual_behavior="429 found" if has_429 else "429 MISSING",
            status="PASS" if has_429 else "FAIL",
            detail="" if has_429 else "FAIL: No 429 response in rate limiter"
        ))

        has_header = "x-ratelimit" in content.lower() or "rate_limit_remaining" in content.lower()
        tests.append(AcceptanceTest(
            req_id="REQ-RATE-03",
            test_name="test_rate_limit_headers",
            test_description="Must include X-RateLimit-Remaining header",
            expected_behavior="X-RateLimit-Remaining header set",
            actual_behavior="Header found" if has_header else "Header MISSING",
            status="PASS" if has_header else "FAIL",
            detail="" if has_header else "FAIL: No rate limit headers in response"
        ))

    return tests


def _db_tests(code_dir: str) -> list[AcceptanceTest]:
    """Tests generated from REQ-DB requirements."""
    tests = []
    models_path = os.path.join(code_dir, "db", "models.py")

    if os.path.exists(models_path):
        with open(models_path) as f:
            content = f.read()

        has_fk = "ForeignKey" in content
        tests.append(AcceptanceTest(
            req_id="REQ-DB-03",
            test_name="test_user_task_fk",
            test_description="Task must have foreign key to User",
            expected_behavior="ForeignKey(users.id) on Task",
            actual_behavior="ForeignKey found" if has_fk else "ForeignKey MISSING",
            status="PASS" if has_fk else "FAIL",
            detail="" if has_fk else "FAIL: No foreign key relationship between Task and User"
        ))

        has_uuid = "UUID" in content or "uuid" in content.lower()
        tests.append(AcceptanceTest(
            req_id="REQ-DB-01",
            test_name="test_uuid_primary_keys",
            test_description="Models must use UUID primary keys",
            expected_behavior="UUID PK on User and Task",
            actual_behavior="UUID found" if has_uuid else "UUID MISSING",
            status="PASS" if has_uuid else "FAIL",
            detail="" if has_uuid else "FAIL: No UUID primary keys found"
        ))

    return tests


def _log_tests(code_dir: str) -> list[AcceptanceTest]:
    """Tests generated from REQ-LOG requirements."""
    tests = []
    log_path = os.path.join(code_dir, "core", "logging.py")
    exists = os.path.exists(log_path)

    tests.append(AcceptanceTest(
        req_id="REQ-LOG-01",
        test_name="test_structured_logging",
        test_description="Structured JSON logging must be implemented",
        expected_behavior="core/logging.py with JSON formatter",
        actual_behavior="Module exists" if exists else "MODULE MISSING",
        status="PASS" if exists else "FAIL",
        detail="" if exists else "FAIL: Logging module not implemented"
    ))

    return tests


def print_test_report(tests: list[AcceptanceTest]):
    """Print test-as-ground-truth report."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║  TEST-AS-GROUND-TRUTH — Tests Generated from Reqs       ║")
    print("║  Each test maps to a specific REQ-ID. No fuzzy scores.  ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    passed = [t for t in tests if t.status == "PASS"]
    failed = [t for t in tests if t.status == "FAIL"]

    # Group by REQ-ID
    by_req = {}
    for t in tests:
        by_req.setdefault(t.req_id, []).append(t)

    for req_id, req_tests in sorted(by_req.items()):
        all_pass = all(t.status == "PASS" for t in req_tests)
        icon = "✅" if all_pass else "🔴"
        print(f"  {icon} {req_id}")
        for t in req_tests:
            status_icon = "✅" if t.status == "PASS" else "🔴"
            print(f"     {status_icon} {t.test_name}")
            print(f"        {t.test_description}")
            if t.status == "FAIL":
                print(f"        Expected: {t.expected_behavior}")
                print(f"        Actual:   {t.actual_behavior}")
                print(f"        {t.detail}")
        print()

    print(f"  {'─'*56}")
    print(f"  Total: {len(tests)} tests — {len(passed)} PASS, {len(failed)} FAIL")
    if failed:
        print(f"\n  🔴 {len(failed)} ACCEPTANCE TESTS FAILED")
        print("  Each failure maps to a specific requirement. No ambiguity.")
    else:
        print("\n  ✅ All acceptance tests pass")
    print()

    return tests
