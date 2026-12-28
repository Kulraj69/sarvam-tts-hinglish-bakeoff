#!/usr/bin/env python3
"""Hinglish telecaller text normalisation — spoken form before TTS.

Implements the 12 rules in docs/pronunciation-fixes.md:
Indian (lakh/crore) grouping, paise kept, OTP digit singles, phone pairs,
Hindi number + English unit, percent, quarter-times, dates, and a pause
before compliance negations. Acronyms (EMI/KYC/PAN/OTP/GST) are left
letter-by-letter for the model; greetings/register are untouched.

Pure text in, text out. No API, no key. A rule only counts as a fix once
an A/B clip pair proves it — this module makes those pairs generatable.
"""
import re

ONES = [
    "shunya", "ek", "do", "teen", "chaar", "paanch", "chheh", "saat",
    "aath", "nau", "dus", "gyaarah", "baarah", "terah", "chaudah",
    "pandrah", "solah", "satrah", "athaarah", "unnees", "bees",
    "ikkees", "baaees", "teees", "chaubees", "pachchees", "chhabbees",
    "sattaaees", "athaaees", "untees", "tees", "iktees", "battees",
    "taintees", "chauntees", "paintees", "chhattees", "saintees",
    "adtees", "untaalees", "chaalees", "iktaalees", "bayaalees",
    "taintaalees", "chavaalees", "paintaalees", "chhiyaalees",
    "saintalees", "adtaalees", "unchaas", "pachaas", "ikyavan",
    "baavan", "tirpan", "chauvan", "pachpan", "chhappan", "sattaavan",
    "athaavan", "unsath", "saath", "iksath", "baasath", "tirsath",
    "chaunsath", "painsath", "chhiyaasath", "sadsath", "adsath",
    "unhattar", "sattar", "ikhattar", "bahattar", "tihattar",
    "chauhattar", "pachhattar", "chhihattar", "satahattar", "athhattar",
    "unaasee", "assee", "ikyaasee", "bayaasee", "tiraasee",
    "chauraasee", "pachaasee", "chhiyaasee", "sataasee", "athaasee",
    "navaasee", "nabbe", "ikyaanve", "baanve", "tiraanve",
    "chauraanve", "pachaanve", "chhiyaanve", "sattaanve", "athaanve",
    "ninyaanve",
]

MONTHS = ("January|February|March|April|May|June|July|August|"
          "September|October|November|December")


def hindi_number(n: int) -> str:
    """0..99,99,99,999 in Indian grouping: crore, lakh, hazaar, sau."""
    if n == 0:
        return ONES[0]
    parts = []
    for value, word in ((10_000_000, "crore"), (100_000, "lakh"),
                        (1_000, "hazaar")):
        q, n = divmod(n, value)
        if q:
            parts.append(f"{hindi_number(q)} {word}")
    q, n = divmod(n, 100)
    if q:
        parts.append(f"{ONES[q]} sau")
    if n:
        parts.append(ONES[n])
    return " ".join(parts)


def _digits_singly(s: str) -> str:
    return ", ".join(ONES[int(d)] for d in s if d.isdigit())


def normalise(text: str) -> str:
    t = text

    # Rule 3: digit strings after OTP/code/PIN, or spaced singles anywhere
    t = re.sub(r"\b(?:\d[ ]){3,}\d\b",
               lambda m: _digits_singly(m.group(0)), t)

    # Rule 4: phone numbers in pairs (5 pairs of 2 digits, spaced)
    def _pairs(m):
        pairs = m.group(0).split()
        return ", ".join(ONES[int(p)] for p in pairs)
    t = re.sub(r"\b(?:\d{2}[ ]){4}\d{2}\b", _pairs, t)

    # Rule 7: quarter / half times before generic numbers (9:45 -> paune dus)
    def _time(m):
        h, mins = int(m.group(1)), int(m.group(2))
        if mins == 45:
            return f"paune {ONES[h + 1]}"
        if mins == 30:
            return f"saadhe {ONES[h]}" if h != 1 else "dedh"
        if mins == 15:
            return f"sava {ONES[h]}"
        if mins == 0:
            return ONES[h]
        return f"{ONES[h]} {ONES[mins]}"
    t = re.sub(r"\b(\d{1,2}):(\d{2})\b", _time, t)

    # Rule 12: date number Hindi, month English (30 December -> tees December)
    t = re.sub(rf"\b(\d{{1,2}})[ ]({MONTHS})\b",
               lambda m: f"{ONES[int(m.group(1))]} {m.group(2)}", t)

    # Rules 1,2,5,6,8: every remaining number (Indian commas or plain)
    # becomes Hindi words; following unit (rupaye/paise/percent/lakh/
    # crore/working hours...) is already spoken-form and stays.
    t = re.sub(r"\b\d{1,3}(?:,\d{2,3})+\b|\b\d+\b",
               lambda m: hindi_number(int(m.group(0).replace(",", ""))), t)

    # Rule 11: pause before compliance negation so prosody can't flatten it
    t = re.sub(r"\b(kabhi(?: bhi)?) (nahi)\b", r"\1, \2", t)
    t = re.sub(r"\b(OTP|PIN) (nahi maangte)\b", r"\1, \2", t)

    return t


if __name__ == "__main__":
    import json, pathlib, sys
    root = pathlib.Path(__file__).resolve().parent.parent
    for name in ("scripts", "stress", "trap"):
        data = json.loads((root / "data" / f"{name}.json").read_text())
        for line in data["lines"]:
            print(f"[{name} {line['id']}] {line['text']}")
            print(f"  -> {normalise(line['text'])}")
