#!/usr/bin/env python3
"""Tests for normalise.py — run: python3 scripts/test_normalise.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from normalise import hindi_number, normalise

CASES = [
    # rule 1 Indian grouping
    ("1,24,750 rupaye", "ek lakh chaubees hazaar saat sau pachaas rupaye"),
    ("11,869 rupaye", "gyaarah hazaar aath sau unhattar rupaye"),
    # rule 2 paise kept
    ("847 rupaye 46 paise", "aath sau saintalees rupaye chhiyaalees paise"),
    # rule 3 OTP singles
    ("OTP hai 9 0 4 4 1 7.", "OTP hai nau, shunya, chaar, chaar, ek, saat."),
    # rule 4 phone pairs
    ("number 98 76 54 32 10 hai",
     "number athaanve, chhihattar, chauvan, battees, dus hai"),
    # rules 5/6/8 scale, percent, Hindi number + English unit
    ("5 lakh", "paanch lakh"),
    ("18 percent GST", "athaarah percent GST"),
    ("24 working hours", "chaubees working hours"),
    # rule 7 quarter time
    ("subah 9:45 baje", "subah paune dus baje"),
    ("shaam 6:30 baje", "shaam saadhe chheh baje"),
    # rule 11 compliance negation pause
    ("OTP ya PIN nahi maangte", "OTP ya PIN, nahi maangte"),
    # rule 12 date
    ("30 December tak", "tees December tak"),
    # acronyms / register untouched
    ("Sat Sri Akal ji, EMI aur KYC", "Sat Sri Akal ji, EMI aur KYC"),
]

for src, want in CASES:
    got = normalise(src)
    assert got == want, f"{src!r} -> {got!r}, want {want!r}"
assert hindi_number(0) == "shunya"
assert hindi_number(100000) == "ek lakh"
assert hindi_number(10000000) == "ek crore"
print(f"OK — {len(CASES) + 3} checks passed")
