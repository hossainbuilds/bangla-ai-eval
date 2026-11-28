"""Load and validate the test-case YAML files in cases/."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

PKG_DIR = Path(__file__).resolve().parent
ROOT = PKG_DIR.parent
# In a git checkout the cases live at the repo root; in an installed wheel
# they are bundled inside the package (see pyproject.toml force-include).
IN_REPO = (ROOT / "pyproject.toml").is_file() and (ROOT / "cases").is_dir()
CASES_DIR = ROOT / "cases" if IN_REPO else PKG_DIR / "cases"
RESULTS_DIR = ROOT / "results" if IN_REPO else Path.cwd() / "results"

MATCH_MODES = {"exact", "contains", "regex"}
CASE_KEYS = {"id", "prompt", "answer", "accept", "match", "pattern", "fold_digits", "note", "author", "verified"}
FILE_KEYS = {"category", "title", "description", "cases"}
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*-\d{3}$")


@dataclass
class CaseFile:
    path: Path
    category: str
    title: str
    description: str
    cases: list[dict] = field(default_factory=list)


def load_file(path: Path) -> CaseFile:
    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    return CaseFile(
        path=path,
        category=data.get("category", ""),
        title=data.get("title", ""),
        description=data.get("description", ""),
        cases=list(data.get("cases") or []),
    )


def load_all(cases_dir: Path = CASES_DIR) -> list[CaseFile]:
    return [load_file(p) for p in sorted(cases_dir.glob("*.yaml"))]


def validate(files: list[CaseFile]) -> list[str]:
    """Return a list of human-readable problems. Empty list = all good."""
    errors: list[str] = []
    seen_ids: dict[str, str] = {}
    seen_prompts: dict[str, str] = {}

    for f in files:
        where = f.path.name
        with open(f.path, encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}
        for key in set(raw) - FILE_KEYS:
            errors.append(f"{where}: unknown top-level key '{key}'")
        if not f.category:
            errors.append(f"{where}: missing 'category'")
        elif f.path.stem != f.category:
            errors.append(f"{where}: file name must match category '{f.category}'")
        if not f.title:
            errors.append(f"{where}: missing 'title'")
        if not f.cases:
            errors.append(f"{where}: no cases")

        for i, c in enumerate(f.cases):
            label = f"{where} case #{i + 1}"
            if not isinstance(c, dict):
                errors.append(f"{label}: must be a mapping")
                continue
            cid = c.get("id")
            if cid:
                label = f"{where} [{cid}]"
            for key in set(c) - CASE_KEYS:
                errors.append(f"{label}: unknown key '{key}'")
            if not cid:
                errors.append(f"{label}: missing 'id'")
            else:
                if not ID_RE.match(str(cid)):
                    errors.append(f"{label}: id must look like '<category>-001'")
                elif f.category and not str(cid).startswith(f.category + "-"):
                    errors.append(f"{label}: id must start with '{f.category}-'")
                if cid in seen_ids:
                    errors.append(f"{label}: duplicate id (also in {seen_ids[cid]})")
                seen_ids[cid] = where
            prompt = str(c.get("prompt") or "").strip()
            if not prompt:
                errors.append(f"{label}: missing 'prompt'")
            elif prompt in seen_prompts:
                errors.append(f"{label}: duplicate prompt (also {seen_prompts[prompt]})")
            else:
                seen_prompts[prompt] = str(cid)
            mode = c.get("match", "exact")
            if mode not in MATCH_MODES:
                errors.append(f"{label}: match must be one of {sorted(MATCH_MODES)}")
            if mode == "regex":
                if not c.get("pattern"):
                    errors.append(f"{label}: regex match needs 'pattern'")
                else:
                    try:
                        re.compile(c["pattern"])
                    except re.error as exc:
                        errors.append(f"{label}: bad regex: {exc}")
            elif c.get("answer") in (None, ""):
                errors.append(f"{label}: missing 'answer'")
            if "accept" in c and not isinstance(c["accept"], list):
                errors.append(f"{label}: 'accept' must be a list")
            if "verified" in c and not isinstance(c["verified"], bool):
                errors.append(f"{label}: 'verified' must be true or false")
            if not c.get("author"):
                errors.append(f"{label}: missing 'author' (your GitHub username)")
    return errors
