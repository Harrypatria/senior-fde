#!/usr/bin/env python3
"""Deterministic trigger eval for the senior-fde skill suite.

Scores each labelled prompt against every skill's (name + description) with a
weighted lexical overlap, penalises tokens that appear after a "Do NOT" clause,
and asserts:
  * every positive prompt routes to its expected skill,
  * every negative prompt (plain coding / support asks) routes to no skill.

Exits 0 on full pass, 1 otherwise. Stdlib only.
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILLS_DIR = ROOT / "skills"

STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "for", "in", "on", "is", "are",
    "with", "from", "into", "do", "not", "use", "when", "before", "after",
    "that", "this", "these", "those", "it", "its", "as", "by", "be", "will",
    "please", "can", "you", "i", "my", "our", "we", "run", "running",
}

TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-]+")


def tokenize(text: str) -> set[str]:
    return {t.lower() for t in TOKEN_RE.findall(text) if t.lower() not in STOPWORDS}


def parse_frontmatter(skill_md: Path) -> tuple[str, str, str]:
    text = skill_md.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise SystemExit(f"[FAIL] Broken frontmatter: {skill_md}")
    fm = parts[1]
    name = re.search(r"^name:\s*(.+)$", fm, re.M)
    desc = re.search(r"^description:\s*(.+)$", fm, re.M)
    if not name or not desc:
        raise SystemExit(f"[FAIL] Missing name/description: {skill_md}")
    return name.group(1).strip(), desc.group(1).strip(), fm


def split_positive_negative(description: str) -> tuple[str, str]:
    """Return (positive_text, negative_text) split on 'Do NOT'."""
    m = re.search(r"(?i)\bdo\s+not\b", description)
    if not m:
        return description, ""
    return description[: m.start()], description[m.end() :]


def load_skills() -> dict[str, dict]:
    skills = {}
    for d in sorted(SKILLS_DIR.iterdir()):
        if not d.is_dir():
            continue
        sm = d / "SKILL.md"
        if not sm.exists():
            continue
        name, desc, _ = parse_frontmatter(sm)
        pos, neg = split_positive_negative(desc)
        skills[name] = {
            "name_tokens": tokenize(name.replace("-", " ")),
            "pos_tokens": tokenize(pos + " " + name.replace("-", " ")),
            "neg_tokens": tokenize(neg),
        }
    return skills


def score(prompt_tokens: set[str], skill: dict) -> float:
    pos_overlap = len(prompt_tokens & skill["pos_tokens"])
    name_overlap = len(prompt_tokens & skill["name_tokens"])
    neg_overlap = len(prompt_tokens & skill["neg_tokens"])
    return pos_overlap + 2.0 * name_overlap - 1.5 * neg_overlap


def best_skill(prompt: str, skills: dict[str, dict], min_score: float) -> str | None:
    pt = tokenize(prompt)
    ranked = sorted(
        ((name, score(pt, s)) for name, s in skills.items()),
        key=lambda x: x[1],
        reverse=True,
    )
    top_name, top_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0.0
    if top_score < min_score or top_score <= second_score:
        return None
    return top_name


# -- Fixture ---------------------------------------------------------------

POSITIVE_CASES = [
    ("using-senior-fde",
     "Act as the senior-fde phase state router and orchestrator for this new engagement."),
    ("senior-fde-discover",
     "Here are raw meeting notes from a client call. Produce DISCOVERY.md."),
    ("senior-fde-recon",
     "Inspect this existing customer codebase and ERP sandbox to produce RECON.md "
     "with asset ontology."),
    ("senior-fde-brd",
     "Turn discovery and recon findings into a stakeholder-ready BRD.md with REQ-XX ids."),
    ("senior-fde-srd",
     "Translate BRD.md into a Software Requirements Document SRD.md with SYS-XX "
     "traceability and API contracts."),
    ("senior-fde-uml",
     "Generate Mermaid UML diagrams (use case, data model, activity flow) in docs/uml."),
    ("senior-fde-plan",
     "Decompose SRD.md and docs/uml into an atomic wave-ordered PLAN.md."),
    ("senior-fde-mvp",
     "Execute the deterministic spec validation gate and scaffold the runnable vertical-slice mvp/ folder."),
    ("senior-fde-verify",
     "Execute the simulation and eval suite against every REQ-XX and SYS-XX; write "
     "VERIFICATION.md."),
    ("senior-fde-handoff",
     "Package the client HANDOFF.md with a 3-minute demo script and production "
     "hardening roadmap."),
    ("senior-fde-eval",
     "Test whether the senior-fde skills trigger on the right prompts and stay "
     "silent on unrelated ones."),
    ("senior-fde-eval-design",
     "Design the EVALS.md rubric and golden task set with graders and pass thresholds before the MVP."),
    ("senior-fde-rollout",
     "Plan the staged production rollout with canary ramp, dashboards, on-call rotation, and rollback runbook in ROLLOUT.md."),
    ("senior-fde-enable",
     "Produce ENABLEMENT.md with role-based training curriculum, hands-on labs, and competency checks for the customer team."),
    ("senior-fde-codify",
     "Harvest reusable skills, patterns, and product-feedback tickets from the engagement into CODIFY.md."),
]

NEGATIVE_CASES = [
    "Rename the variable `foo` to `bar` in utils.py.",
    "Fix this TypeError in my Django view.",
    "Write a regex to validate email addresses.",
    "Add a dark-mode toggle to my React dashboard.",
    "Explain how Python's GIL works.",
    "Refactor this function to be more Pythonic.",
    "Set up a GitHub Actions workflow to run pytest.",
]


def main() -> int:
    skills = load_skills()
    expected_skills = {
        "using-senior-fde", "senior-fde-discover", "senior-fde-recon",
        "senior-fde-brd", "senior-fde-srd", "senior-fde-uml",
        "senior-fde-plan", "senior-fde-mvp", "senior-fde-verify",
        "senior-fde-handoff", "senior-fde-eval",
        "senior-fde-eval-design", "senior-fde-rollout",
        "senior-fde-enable", "senior-fde-codify",
    }
    missing = expected_skills - skills.keys()
    if missing:
        print(f"[FAIL] Missing registered skills: {sorted(missing)}")
        return 1

    MIN_SCORE = 2.0
    failures: list[str] = []

    print(f"Loaded {len(skills)} skills from {SKILLS_DIR}")
    print(f"Running {len(POSITIVE_CASES)} positive + {len(NEGATIVE_CASES)} negative prompts...\n")

    for expected, prompt in POSITIVE_CASES:
        got = best_skill(prompt, skills, MIN_SCORE)
        tag = "PASS" if got == expected else "FAIL"
        if got != expected:
            failures.append(f"positive: expected={expected} got={got} prompt={prompt!r}")
        print(f"  [{tag}] positive -> {expected:22s} | matched={got}")

    for prompt in NEGATIVE_CASES:
        got = best_skill(prompt, skills, MIN_SCORE)
        tag = "PASS" if got is None else "FAIL"
        if got is not None:
            failures.append(f"negative: unexpectedly matched {got} prompt={prompt!r}")
        print(f"  [{tag}] negative -> (none expected)       | matched={got}")

    print()
    if failures:
        for f in failures:
            print(f"[FAIL] {f}")
        print(f"\n[FAIL] {len(failures)} eval(s) failed.")
        return 1
    print(f"[PASS] All {len(POSITIVE_CASES)} positives routed; all {len(NEGATIVE_CASES)} negatives stayed silent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
