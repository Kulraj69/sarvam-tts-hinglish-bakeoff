# Does it sound like us?

A Hinglish/Punjabi TTS bake-off for real call-centre scripts — built for the
**Sarvam Year-End Hackathon (25–30 Dec 2026), Beta Testers track**.

I run voice agents for Indian call centres. The question that decides whether
a TTS model can work a real floor is not "does it sound nice reading English?"
— it is: **does it sound like us?** Can it say a payment reminder in Hinglish,
with the amount, the date and the code-switching, the way a telecaller in
Patiala or Koramangala actually would?

## Method

- **20 real telecaller lines** (`data/scripts.json`) — payment reminders, KYC,
  delivery reschedules, appointment confirmations — in Hinglish with Punjabi
  mix, including ₹ amounts, dates and OTP-style digit strings.
- Each line is generated with **Sarvam's latest TTS model** (Beta Testers
  early access) and the public **Bulbul** baseline.
- **Blind A/B player:** listeners hear both clips without labels and pick
  which sounds like a real agent.
- **Scorecard** per model, QA-manager style:
  - Naturalness (does it sound like a person, not a readout?)
  - Code-switch handling (English words inside Hindi/Punjabi sentences)
  - Numbers & dates (₹ amounts, due dates, digit-by-digit OTPs)
  - Latency (time to first audio / total generation time)

## Plan

- **25 Dec:** repo + script set (this commit)
- **26 Dec:** generation pipeline, first 20 clips per model
- **27 Dec:** blind A/B page live
- **28 Dec:** scorecard + numbers/dates stress set, detailed feedback filed
- **29 Dec:** results write-up + demo video
- **30 Dec:** final submission

## Setup

```bash
cp .env.example .env   # add your Sarvam API key — never commit it
python scripts/generate.py --help
```

The API key is read from the `SARVAM_API_KEY` environment variable only.
No keys are committed to this repo; generated audio lands in `results/audio/`
(gitignored) and only scores/notes are published.

## Results

Coming 28–29 Dec in `results/`.
