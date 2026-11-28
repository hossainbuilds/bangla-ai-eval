"""Scoring: does a model response match a test case?

Match modes (set per case with `match:`):
  exact     normalized response equals one accepted answer (default)
  contains  an accepted answer appears inside the normalized response
  regex     the normalized response matches `pattern`

`answer` is the canonical answer; `accept` lists other spellings that are also correct
(Bangla often has more than one accepted spelling, e.g. ষোলো / ষোল).
"""

from __future__ import annotations

import re

from .normalize import normalize


def accepted_answers(case: dict) -> list[str]:
    answers = [case["answer"]] if case.get("answer") is not None else []
    answers += list(case.get("accept") or [])
    return [str(a) for a in answers]


def candidate_texts(response: str) -> list[str]:
    """The full response, plus its first non-empty line.

    Models are asked to reply with only the answer, but some add a second line of
    explanation. Checking the first line too keeps scoring fair without rewarding
    long answers in `exact` mode.
    """
    if not response:
        return [""]
    lines = [ln for ln in response.splitlines() if ln.strip()]
    out = [response]
    if lines and lines[0] != response:
        out.append(lines[0])
    return out


def is_correct(case: dict, response: str) -> bool:
    mode = case.get("match", "exact")
    fold = bool(case.get("fold_digits", False))

    if mode == "regex":
        pattern = re.compile(case["pattern"])
        return any(pattern.search(normalize(t, fold_digits=fold)) for t in candidate_texts(response))

    golds = {normalize(a, fold_digits=fold) for a in accepted_answers(case)}
    golds.discard("")
    if not golds:
        return False

    for text in candidate_texts(response):
        got = normalize(text, fold_digits=fold)
        if mode == "exact" and got in golds:
            return True
        if mode == "contains" and any(g in got for g in golds):
            return True
    return False
