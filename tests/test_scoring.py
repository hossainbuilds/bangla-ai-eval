from bangla_eval.normalize import normalize, to_ascii_digits, to_bangla_digits
from bangla_eval.scoring import is_correct


def test_digit_conversion_round_trip():
    assert to_bangla_digits("1971") == "১৯৭১"
    assert to_ascii_digits("১৯৭১") == "1971"


def test_normalize_strips_punctuation_markdown_and_dari():
    assert normalize("**ঢাকা।**") == "ঢাকা"
    assert normalize("  ঢাকা.  ") == "ঢাকা"


def test_normalize_removes_invisible_joiners():
    assert normalize("র‍যাব") == normalize("রযাব")


def test_normalize_composes_unicode():
    # "য়" can be one code point (U+09DF) or য + nukta (U+09AF U+09BC); both must compare equal.
    assert normalize("য়") == normalize("য়")


def test_exact_match_and_accepted_spellings():
    case = {"answer": "ষোলো", "accept": ["ষোল"]}
    assert is_correct(case, "ষোলো")
    assert is_correct(case, "ষোল।")
    assert not is_correct(case, "ষোলোটি আম")


def test_exact_mode_checks_first_line_only_as_fallback():
    case = {"answer": "ঢাকা"}
    assert is_correct(case, "ঢাকা\nএটি বাংলাদেশের রাজধানী।")
    assert not is_correct(case, "বাংলাদেশের রাজধানী ঢাকা")


def test_contains_mode():
    case = {"answer": "ঢাকা", "match": "contains"}
    assert is_correct(case, "বাংলাদেশের রাজধানী ঢাকা")


def test_fold_digits_accepts_either_script():
    case = {"answer": "২০২২", "fold_digits": True}
    assert is_correct(case, "2022")
    assert is_correct(case, "২০২২")


def test_digits_matter_when_not_folded():
    case = {"answer": "১৯৭১"}
    assert not is_correct(case, "1971")


def test_regex_mode():
    case = {"match": "regex", "pattern": r"^১৪\s*এপ্রিল$"}
    assert is_correct(case, "১৪ এপ্রিল")
    assert not is_correct(case, "১৫ এপ্রিল")


def test_empty_response_is_wrong():
    assert not is_correct({"answer": "ঢাকা"}, "")


def test_retry_wait_uses_retry_after_then_backoff():
    from bangla_eval.providers import _retry_wait

    assert _retry_wait(0, "7") == 7.0
    assert _retry_wait(0, "9999") == 120.0
    assert _retry_wait(0, "Wed, 21 Oct 2015 07:28:00 GMT") == 2.0
    assert [_retry_wait(a, None) for a in range(6)] == [2.0, 4.0, 8.0, 16.0, 32.0, 60.0]


def test_real_cases_accept_correct_answers_with_extra_words():
    """Correct answers that only add a case ending or a short sentence must score as correct."""
    from bangla_eval.cases import load_all
    cases = {c["id"]: c for f in load_all() for c in f.cases}
    assert is_correct(cases["bangla-calendar-013"], "পৌষ মাসে")
    assert is_correct(cases["bangla-calendar-012"], "বৈশাখ মাস ৩১ দিনের।")
    assert is_correct(cases["bd-facts-018"], "বগুড়া মিষ্টি দইয়ের জন্য বিখ্যাত।")
    assert is_correct(cases["banglish-004"], "ভাই, দাম কতো?")
    assert is_correct(cases["number-words-023"], "তিন লাখ পঞ্চাশ হাজার")
    # A wrong month must still fail.
    assert not is_correct(cases["bangla-calendar-013"], "মাঘ মাসে")
