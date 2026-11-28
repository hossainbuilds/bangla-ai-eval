"""Run a model over the cases and score it."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from . import __version__
from .cases import CaseFile
from .scoring import is_correct


def run(provider, files: list[CaseFile], *, only_verified: bool = False, limit: int | None = None,
        progress=None) -> dict:
    results = []
    count = 0
    for f in files:
        for c in f.cases:
            if only_verified and not c.get("verified"):
                continue
            if limit is not None and count >= limit:
                break
            count += 1
            error = None
            try:
                response = provider.ask(c["prompt"])
            except Exception as exc:  # recorded per case, so one failure never kills the run
                response, error = "", str(exc)
            ok = error is None and is_correct(c, response)
            results.append({
                "id": c["id"], "category": f.category, "prompt": c["prompt"],
                "expected": c.get("answer", c.get("pattern")), "response": response,
                "correct": ok, "error": error,
            })
            if progress:
                progress(c["id"], ok, error)
    return {
        "model": provider.name,
        "benchmark_version": __version__,
        "date": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "only_verified": only_verified,
        "results": results,
    }


def summarize(run_data: dict) -> dict:
    by_cat: dict[str, list[int]] = {}
    for r in run_data["results"]:
        tot = by_cat.setdefault(r["category"], [0, 0])
        tot[0] += int(r["correct"])
        tot[1] += 1
    correct = sum(v[0] for v in by_cat.values())
    total = sum(v[1] for v in by_cat.values())
    return {
        "model": run_data["model"],
        "overall": (correct, total),
        "categories": {k: tuple(v) for k, v in sorted(by_cat.items())},
        "errors": sum(1 for r in run_data["results"] if r["error"]),
    }


def save(run_data: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    safe = "".join(ch if ch.isalnum() or ch in "-._" else "_" for ch in run_data["model"])
    path = out_dir / f"{run_data['date'][:10]}_{safe}.json"
    path.write_text(json.dumps(run_data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def hardest(runs: list[dict], min_failed: int = 1) -> list[dict]:
    """Cases that stumped models: the 'Hall of Fame' of questions AI gets wrong.

    Sorted by how many models failed (most first). API errors are not counted as failures.
    """
    stats: dict[str, dict] = {}
    for data in runs:
        for r in data["results"]:
            if r["error"]:
                continue
            s = stats.setdefault(r["id"], {"id": r["id"], "category": r["category"], "prompt": r["prompt"],
                                           "expected": r["expected"], "failed_by": [], "passed_by": []})
            (s["passed_by"] if r["correct"] else s["failed_by"]).append(
                {"model": data["model"], "response": r["response"]})
    out = [s for s in stats.values() if len(s["failed_by"]) >= min_failed]
    return sorted(out, key=lambda s: (-len(s["failed_by"]), len(s["passed_by"]), s["id"]))


def hall_of_fame_markdown(cases: list[dict], top: int = 20) -> str:
    if not cases:
        return "_No model has failed a case yet._"
    lines = ["| Question | Correct answer | Models that got it wrong |", "|---|---|---|"]
    for s in cases[:top]:
        wrong = ", ".join(f"{f['model']} (“{f['response'].strip()[:40]}”)" for f in s["failed_by"])
        total = len(s["failed_by"]) + len(s["passed_by"])
        lines.append(f"| {s['prompt']} | **{s['expected']}** | {len(s['failed_by'])}/{total}: {wrong} |")
    return "\n".join(lines)


def markdown_table(summaries: list[dict]) -> str:
    cats = sorted({c for s in summaries for c in s["categories"]})
    head = "| Model | Overall | " + " | ".join(cats) + " |"
    sep = "|---|---|" + "---|" * len(cats)
    rows = []
    for s in sorted(summaries, key=lambda s: -(s["overall"][0] / max(s["overall"][1], 1))):
        c, t = s["overall"]
        cells = []
        for cat in cats:
            if cat in s["categories"]:
                cc, ct = s["categories"][cat]
                cells.append(f"{100 * cc / ct:.0f}%")
            else:
                cells.append("–")
        rows.append(f"| {s['model']} | **{100 * c / max(t, 1):.1f}%** ({c}/{t}) | " + " | ".join(cells) + " |")
    return "\n".join([head, sep, *rows])
