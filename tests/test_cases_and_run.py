from pathlib import Path

import yaml

from bangla_eval.cases import load_all, validate
from bangla_eval.providers import Mock
from bangla_eval.run import hall_of_fame_markdown, hardest, markdown_table, run, summarize
from bangla_eval.scoring import is_correct


def test_repository_cases_are_valid():
    files = load_all()
    assert files, "no case files found"
    assert validate(files) == []


def test_every_canonical_answer_scores_as_correct():
    # Guards against a case whose own answer would be marked wrong (typo in accept/pattern, etc.)
    # Regex cases are checked too whenever they carry an example `answer`.
    for f in load_all():
        for c in f.cases:
            if c.get("answer") is not None:
                assert is_correct(c, str(c["answer"])), c["id"]


def _write(tmp_path: Path, doc: dict) -> Path:
    p = tmp_path / f"{doc['category']}.yaml"
    p.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    return tmp_path


def test_validator_catches_common_mistakes(tmp_path):
    _write(tmp_path, {"category": "demo", "title": "Demo", "cases": [
        {"id": "demo-001", "prompt": "প্রশ্ন", "answer": "উত্তর", "author": "a"},
        {"id": "demo-001", "prompt": "প্রশ্ন", "answer": "", "author": "a"},
        {"id": "wrong-002", "prompt": "অন্য", "answer": "x", "colour": "red"},
    ]})
    errors = "\n".join(validate(load_all(tmp_path)))
    assert "duplicate id" in errors
    assert "duplicate prompt" in errors
    assert "missing 'answer'" in errors
    assert "must start with 'demo-'" in errors
    assert "unknown key 'colour'" in errors
    assert "missing 'author'" in errors


def test_mock_run_end_to_end():
    files = load_all()
    provider = Mock({c["prompt"]: str(c["answer"]) for f in files for c in f.cases})
    data = run(provider, files)
    s = summarize(data)
    correct, total = s["overall"]
    assert total == sum(len(f.cases) for f in files)
    assert 0 < correct < total  # mock answers every second case correctly
    table = markdown_table([s])
    assert table.startswith("| Model | Overall |")
    assert "mock" in table


def test_hardest_ranks_cases_by_failures_and_ignores_errors():
    def r(cid, ok, err=None):
        return {"id": cid, "category": "demo", "prompt": f"প্রশ্ন {cid}", "expected": "x",
                "response": "" if err else ("x" if ok else "ভুল"), "correct": ok, "error": err}

    runs = [
        {"model": "a", "results": [r("demo-001", False), r("demo-002", True), r("demo-003", False, err="timeout")]},
        {"model": "b", "results": [r("demo-001", False), r("demo-002", False), r("demo-003", False)]},
    ]
    ranked = hardest(runs)
    # 001 failed by both; 003 failed by every model that answered (1/1); 002 failed by 1 of 2
    assert [s["id"] for s in ranked] == ["demo-001", "demo-003", "demo-002"]
    assert len(ranked[0]["failed_by"]) == 2
    assert len(ranked[1]["failed_by"]) == 1 and not ranked[1]["passed_by"]  # model a's API error is ignored
    md = hall_of_fame_markdown(ranked)
    assert "2/2" in md and "প্রশ্ন demo-001" in md
    assert hall_of_fame_markdown([]).startswith("_No model")


def test_export_records_have_stable_schema(tmp_path):
    import json
    from bangla_eval.cases import load_all
    from bangla_eval.export import write_jsonl

    out = tmp_path / "test.jsonl"
    n = write_jsonl(load_all(), out)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert n == len(rows) > 0
    keys = set(rows[0])
    for r in rows:
        assert set(r) == keys
        assert all(v is not None for v in r.values())
        assert isinstance(r["accept"], list)
        if r["match"] != "regex":
            assert r["answer"] in r["accept"]
