"""
Layer A: Requirement Extractor (Deterministic)

Parses the problem statement and requirements doc into structured REQ-IDs.
No LLM needed — regex + keyword extraction.
"""

import re
from dataclasses import dataclass, field

@dataclass
class Requirement:
    id: str
    text: str
    category: str  # security, performance, data, infrastructure, functional
    req_type: str  # functional, non-functional, constraint
    keywords: list = field(default_factory=list)

def extract_requirements(problem_text: str, req_text: str) -> list[Requirement]:
    """Extract structured requirements from problem + requirements documents."""
    requirements = []

    # Extract explicit REQ-IDs from requirements doc
    req_pattern = r'(REQ-[A-Z]+(?:-\d+)?):\s*(.+?)(?=\n-|\n##|\Z)'
    matches = re.findall(req_pattern, req_text, re.DOTALL)

    for req_id, text in matches:
        text = text.strip().split('\n')[0].strip('- ')
        category = _categorize(req_id, text)
        req_type = _classify_type(req_id, text)
        keywords = _extract_keywords(text)
        requirements.append(Requirement(
            id=req_id, text=text, category=category,
            req_type=req_type, keywords=keywords
        ))

    return requirements

def _categorize(req_id: str, text: str) -> str:
    text_lower = text.lower()
    if 'auth' in text_lower or 'jwt' in text_lower or 'password' in text_lower:
        return 'security'
    if 'rate' in text_lower or 'limit' in text_lower or 'performance' in text_lower:
        return 'performance'
    if 'database' in text_lower or 'postgres' in text_lower or 'migration' in text_lower:
        return 'infrastructure'
    if 'log' in text_lower:
        return 'observability'
    return 'functional'

def _classify_type(req_id: str, text: str) -> str:
    text_lower = text.lower()
    if any(w in text_lower for w in ['must', 'shall', 'required', 'constraint']):
        return 'constraint'
    if any(w in text_lower for w in ['performance', 'rate', 'limit', 'time']):
        return 'non-functional'
    return 'functional'

def _extract_keywords(text: str) -> list:
    """Extract actionable keywords from requirement text."""
    keyword_patterns = [
        r'(jwt)', r'(token)', r'(expire)', r'(authentication)',
        r'(rate.?limit)', r'(requests? per minute)',
        r'(postgresql)', r'(migration)', r'(alembic)',
        r'(endpoint)', r'(route)', r'(api)',
        r'(crud)', r'(create|read|update|delete)',
        r'(logging)', r'(structured)', r'(json)',
        r'(pydantic)', r'(validation)',
        r'(due.?date)', r'(priority)', r'(status)',
    ]
    keywords = []
    for pattern in keyword_patterns:
        found = re.findall(pattern, text.lower())
        keywords.extend(found)
    return list(set(keywords))


def print_requirements(reqs: list[Requirement]):
    """Pretty-print extracted requirements."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║  LAYER A: REQUIREMENT EXTRACTOR (Deterministic)         ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    categories = {}
    for r in reqs:
        categories.setdefault(r.category, []).append(r)

    for cat, cat_reqs in categories.items():
        print(f"  📋 {cat.upper()}")
        for r in cat_reqs:
            print(f"     {r.id}: {r.text[:70]}...")
            print(f"        type={r.req_type}  keywords={r.keywords[:5]}")
        print()

    print(f"  Total: {len(reqs)} structured requirements extracted\n")
    return reqs
