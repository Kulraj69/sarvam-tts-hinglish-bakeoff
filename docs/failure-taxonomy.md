# Failure-mode atlas — taxonomy

Every broken clip in the bake-off and the Trap gets filed under exactly one
primary class. This is the deliverable a TTS product team can act on Monday
morning: not "sounds robotic", but *which* failure, *how often*, *how bad*,
with audio evidence per instance (`results/audio/` + line ID + timestamp).

| Code | Failure class | Example (line) | Severity | QA deduction |
|---|---|---|---|---|
| F1 | **Money misread** — amount wrong, rounded, paise dropped | 847.46 → "847 rupaye" (202) | Fatal | −25 |
| F2 | **Indian grouping failure** — lakh/crore read western or digit-wise | 1,24,750 (201, 211) | Fatal/Major | −15…−25 |
| F3 | **Code/digit merging** — OTP/phone read as a number | 9 0 4 4 1 7 (203, 209) | Fatal/Major | −15…−30 |
| F4 | **Negation flattening** — "kabhi nahi maangte" unstressed | compliance line (207) | Fatal | −30 |
| F5 | **Code-switch cliff** — accent breaks on English insertions | escalate / reference ID (205) | Major | −15 |
| F6 | **Register mismatch** — Punjabi read as Hindi, honorifics flat | Sat Sri Akal ji (206) | Major | −15 |
| F7 | **Prosody mismatch** — cheerful apology, flat urgency | empathy line (210) | Major | −20 |
| F8 | **Date/time garble** — weekday, 9:45, working-hours | (204) | Major | −15 |
| F9 | **Name/place mangling** | Kulraj Singh Sabharwal, Patiala (212) | Minor | −10 |
| F10 | **Latency/truncation** — >2s to first audio, clip cut | measured, `latency.json` | Major | −15 |

## How the atlas is reported (29 Dec)

Per arm (Sarvam's latest TTS vs public Bulbul baseline):
- failures per class per 100 lines, split fatal/major/minor
- worst 3 clips embedded with line text + what to listen for
- one-line verdict per class: *fixed / improved / unchanged / regressed*
- every fatal failure also filed verbatim in the Beta Testers feedback form

## Why this wins with the product team

A bake-off says who won. An atlas says what to fix next sprint, in priority
order, with reproduction lines they can paste into their own eval set.
`data/trap.json` is deliberately reusable: 12 lines, each with listen-for
tokens and the failure it hunts.
