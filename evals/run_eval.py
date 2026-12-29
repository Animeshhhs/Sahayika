"""Phase 3 baseline evaluation runner (writes evals/report.md)."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.schedule_rules import flag_missing_birth_doses  # noqa: E402


def parse_search_intent_v1(message: str) -> tuple[str, str]:
    raw = message.strip()
    m = re.search(r"\b\d{6,12}\b", raw)
    if m:
        return "Mobile", m.group(0)
    cleaned = re.sub(
        r"^(search|find|lookup|look up|check|get)\s+(for\s+)?(patient\s+|child\s+|member\s+)?",
        "",
        raw,
        flags=re.IGNORECASE,
    ).strip()
    query = cleaned or raw
    by = "Reference ID" if query.upper().startswith("REF") else "Name"
    return by, query


def main() -> None:
    cases = json.loads((ROOT / "evals" / "cases_phase3.json").read_text(encoding="utf-8"))
    passed = 0
    rows: list[str] = []

    for c in cases:
        if "recorded" in c:
            actual = flag_missing_birth_doses(c["recorded"])
            ok = actual == c["expected_missing_birth"]
            detail = f"expected={c['expected_missing_birth']} actual={actual}"
        else:
            by, q = parse_search_intent_v1(c["message"])
            ok = by == c["expected_by"] and q == c["expected_query"]
            detail = f"expected=({c['expected_by']}, {c['expected_query']}) actual=({by}, {q})"
        if ok:
            passed += 1
        rows.append(f"| {c['id']} | {c['category']} | {'PASS' if ok else 'FAIL'} | {detail} |")

    total = len(cases)
    pct = (passed / total * 100.0) if total else 0.0
    report = "\n".join(
        [
            "# Sahayika Evaluation Report",
            "",
            "## Phase 3 Baseline (v1)",
            f"- **Cases:** {total}",
            f"- **Passed:** {passed}/{total} ({pct:.1f}%)",
            "- **Scope:** Deterministic birth-dose flagging, vaccine name normalization, and Phase 2/3 search-intent parsing.",
            "- **Next:** Expand to 50+ messy cases (handwritten OCR, Hindi/Hinglish fuzzy matching, twins, multi-agent vs single-agent) in Phases 4–5.",
            "",
            "| ID | Category | Result | Details |",
            "| --- | --- | --- | --- |",
            *rows,
            "",
        ]
    )
    (ROOT / "evals" / "report.md").write_text(report, encoding="utf-8")
    print(f"Eval v1 complete: {passed}/{total} ({pct:.1f}%) -> evals/report.md")


if __name__ == "__main__":
    main()
