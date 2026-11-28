"""Command line: python -m bangla_eval <validate|stats|run|report>"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .cases import CASES_DIR, RESULTS_DIR, load_all, validate
from .providers import Anthropic, Mock, OpenAICompatible
from .run import hall_of_fame_markdown, hardest, markdown_table, run, save, summarize


def _utf8_stdout() -> None:
    # Windows consoles default to a legacy code page and crash on Bangla text.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def cmd_validate(args) -> int:
    files = load_all(Path(args.cases))
    errors = validate(files)
    n = sum(len(f.cases) for f in files)
    if errors:
        print(f"✗ {len(errors)} problem(s) in {n} cases:")
        for e in errors:
            print("  -", e)
        return 1
    print(f"✓ {n} cases in {len(files)} files are valid")
    return 0


def cmd_stats(args) -> int:
    files = load_all(Path(args.cases))
    total = verified = 0
    print(f"{'category':<20} {'cases':>6} {'verified':>9}")
    for f in files:
        v = sum(1 for c in f.cases if c.get("verified"))
        total += len(f.cases)
        verified += v
        print(f"{f.category:<20} {len(f.cases):>6} {v:>9}")
    authors = sorted({c.get("author") for f in files for c in f.cases if c.get("author")})
    print(f"{'TOTAL':<20} {total:>6} {verified:>9}")
    print(f"authors: {len(authors)} ({', '.join(authors)})")
    return 0


def _provider(args):
    if args.provider == "openai":
        return OpenAICompatible(args.model, base_url=args.base_url, api_key_env=args.api_key_env or "OPENAI_API_KEY")
    if args.provider == "anthropic":
        return Anthropic(args.model, api_key_env=args.api_key_env or "ANTHROPIC_API_KEY")
    files = load_all(Path(args.cases))
    return Mock({c["prompt"]: str(c.get("answer", "")) for f in files for c in f.cases})


def cmd_run(args) -> int:
    files = load_all(Path(args.cases))
    errors = validate(files)
    if errors:
        print("Fix the case files first (python -m bangla_eval validate).")
        return 1
    provider = _provider(args)

    def progress(cid, ok, err):
        mark = "!" if err else ("✓" if ok else "✗")
        print(f"  {mark} {cid}" + (f"  ({err[:80]})" if err else ""))

    data = run(provider, files, only_verified=args.only_verified, limit=args.limit,
               progress=None if args.quiet else progress)
    path = save(data, Path(args.out))
    s = summarize(data)
    c, t = s["overall"]
    print(f"\n{s['model']}: {c}/{t} correct ({100 * c / max(t, 1):.1f}%), {s['errors']} errors → {path}")
    return 0


def cmd_report(args) -> int:
    paths = [Path(p) for p in args.files] or sorted(Path(args.out).glob("*.json"))
    if not paths:
        print("No result files found.")
        return 1
    summaries = [summarize(json.loads(p.read_text(encoding="utf-8"))) for p in paths]
    print(markdown_table(summaries))
    return 0


def cmd_hardest(args) -> int:
    paths = [Path(p) for p in args.files] or sorted(Path(args.out).glob("*.json"))
    if not paths:
        print("No result files found.")
        return 1
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    print(hall_of_fame_markdown(hardest(runs, min_failed=args.min_failed), top=args.top))
    return 0


def cmd_export(args) -> int:
    from .export import write_jsonl
    files = load_all(Path(args.cases))
    problems = validate(files)
    if problems:
        print(f"✗ {len(problems)} problem(s); run `validate` and fix them before exporting")
        return 1
    out = Path(args.out)
    n = write_jsonl(files, out)
    print(f"wrote {n} cases → {out}")
    return 0


def main(argv=None) -> int:
    _utf8_stdout()
    p = argparse.ArgumentParser(prog="bangla_eval", description="Open benchmark for AI models on Bangla.")
    p.add_argument("--cases", default=str(CASES_DIR), help="folder with case YAML files")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="check every case file")
    sub.add_parser("stats", help="count cases per category")

    r = sub.add_parser("run", help="run a model over the cases")
    r.add_argument("--provider", choices=["openai", "anthropic", "mock"], required=True)
    r.add_argument("--model", default="mock")
    r.add_argument("--base-url", default="https://api.openai.com/v1",
                   help="OpenAI-compatible endpoint (Gemini, OpenRouter, Ollama...)")
    r.add_argument("--api-key-env", help="name of the env var holding the API key")
    r.add_argument("--only-verified", action="store_true", help="skip cases not yet checked by a reviewer")
    r.add_argument("--limit", type=int, help="run only the first N cases")
    r.add_argument("--out", default=str(RESULTS_DIR))
    r.add_argument("--quiet", action="store_true")

    rep = sub.add_parser("report", help="markdown table from result files")
    rep.add_argument("files", nargs="*")
    rep.add_argument("--out", default=str(RESULTS_DIR))

    h = sub.add_parser("hardest", help="Hall of Fame: questions that models got wrong")
    h.add_argument("files", nargs="*")
    h.add_argument("--out", default=str(RESULTS_DIR))
    h.add_argument("--min-failed", type=int, default=1)
    h.add_argument("--top", type=int, default=20)

    e = sub.add_parser("export", help="write all cases as one JSONL file (Hugging Face / lm-eval)")
    e.add_argument("--out", default="test.jsonl")

    args = p.parse_args(argv)
    return {"validate": cmd_validate, "stats": cmd_stats, "run": cmd_run, "report": cmd_report,
            "hardest": cmd_hardest, "export": cmd_export}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
