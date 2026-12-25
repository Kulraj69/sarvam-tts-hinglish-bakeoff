# Scorecard rubric — QA-manager style

Every clip is scored blind (A/B order randomised per listener, labels hidden
until voting ends). Same four dimensions a BPO QA team would use on a real
floor, each 1–5, plus a forced choice: *which one sounds like a real agent?*

| Dimension | 1 | 3 | 5 |
|---|---|---|---|
| **Naturalness** | Obvious readout, robotic pauses | Understandable, flat prosody | Sounds like a person who says this 200×/day |
| **Code-switch** | English words mangled / Hindi-ised wrongly | English intelligible, accent breaks | Hinglish flows the way agents actually speak |
| **Numbers & dates** | Amount/date/digits wrong or garbled | Correct but effortful (digit-by-digit where grouped expected) | ₹ amounts, dates, OTP strings exactly as a human reads them |
| **Latency** | >5s to audio | 2–5s | <2s (measured, not voted — `results/latency.json`) |

## Rules that keep it honest

- **Blind:** the player never shows which arm is A or B until all votes are in.
- **Same lines, same settings:** identical text, sample rate and preprocessing
  for both arms; only the model/speaker config differs.
- **Failures count:** a clip that errors, truncates or misreads a number is
  scored, not regenerated until it sounds good. Rough edges go in the
  feedback notes verbatim — that is the Beta Testers deliverable.
- **Stress set separate:** `data/stress.json` (amounts with paise, lakh,
  weekdays, OTP strings, Punjabi) is reported apart from the main 20 so a
  good average cannot hide a numbers problem.
- **Report the split, not just the winner:** win-rate per category
  (payment / KYC / delivery / collections) and per dimension.

## Verdict template (29 Dec)

> On N blind votes across 20 telecaller lines, Sarvam's latest TTS won X%
> of forced choices vs the public Bulbul baseline. Biggest gap: <dimension>.
> Still breaks on: <specific lines/numbers, with clip timestamps>.
