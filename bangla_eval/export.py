"""Export the cases as flat JSONL, e.g. for a Hugging Face dataset or lm-evaluation-harness.

Every record has the same keys and types (no nulls), so dataset loaders infer
one stable schema.
"""

from __future__ import annotations

import json
from pathlib import Path

from .cases import CaseFile
from .scoring import accepted_answers


def to_records(files: list[CaseFile]) -> list[dict]:
    records = []
    for f in files:
        for c in f.cases:
            records.append({
                "id": c["id"],
                "category": f.category,
                "prompt": c["prompt"],
                "answer": "" if c.get("answer") is None else str(c["answer"]),
                "accept": accepted_answers(c),
                "match": c.get("match", "exact"),
                "pattern": c.get("pattern") or "",
                "fold_digits": bool(c.get("fold_digits", False)),
                "author": c.get("author", ""),
                "verified": bool(c.get("verified", False)),
            })
    return records


def write_jsonl(files: list[CaseFile], path: Path) -> int:
    records = to_records(files)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(records)
