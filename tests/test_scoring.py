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
