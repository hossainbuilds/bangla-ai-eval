"""Text normalization used before comparing a model's answer with the expected one.

Bangla text that *looks* identical can differ at the byte level (composed vs decomposed
characters, invisible joiners). We normalize both sides so a model is never marked wrong
for an invisible difference, while real spelling differences still count.
"""

from __future__ import annotations

import re
import unicodedata

BN_DIGITS = "০১২৩৪৫৬৭৮৯"
ASCII_DIGITS = "0123456789"
_TO_ASCII = str.maketrans(BN_DIGITS, ASCII_DIGITS)
_TO_BN = str.maketrans(ASCII_DIGITS, BN_DIGITS)

# Zero-width joiner / non-joiner / space, BOM, soft hyphen: invisible, never meaningful for scoring.
_INVISIBLE = re.compile("[​‌‍﻿­]")
# Punctuation a model may wrap a short answer in. Note: "।" is the Bangla full stop (dari).
_EDGE_PUNCT = " \t\r\n.,;:!?।॥\"'`*_()[]{}“”‘’«»-–—"
_SPACES = re.compile(r"\s+")


def to_ascii_digits(text: str) -> str:
    return text.translate(_TO_ASCII)


def to_bangla_digits(text: str) -> str:
    return text.translate(_TO_BN)


def normalize(text: str, *, fold_digits: bool = False, casefold: bool = True) -> str:
    """Normalize an answer for comparison.

    - Unicode NFC (composed form), invisible characters removed
    - whitespace collapsed, surrounding punctuation/markdown stripped
    - optional: Bangla digits folded to ASCII so "১৬" == "16"
    - Latin text casefolded (Bangla has no case, so this only affects English parts)
    """
    if text is None:
        return ""
    t = unicodedata.normalize("NFC", str(text))
    t = _INVISIBLE.sub("", t)
    t = _SPACES.sub(" ", t).strip(_EDGE_PUNCT)
    if fold_digits:
        t = to_ascii_digits(t)
    if casefold:
        t = t.casefold()
    return t
