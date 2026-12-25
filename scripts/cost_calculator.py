#!/usr/bin/env python3
"""Latency + cost per 1,000 calls calculator.

Judges ask "nice demo, what does it cost on a real floor?" This answers
with measured latency (results/latency.json when present) and explicit,
editable assumptions - no invented Sarvam pricing. Pass your actual
per-character / per-minute rate via flags once known from Indus billing.

Usage:
  python scripts/cost_calculator.py --chars-per-call 900 --rate-per-1k-chars 0
  python scripts/cost_calculator.py --calls-per-day 5000 --agents-replaced 40
"""
import argparse, json, os, statistics

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--chars-per-call", type=float, default=900,
                   help="TTS characters spoken per call (agent side only)")
    p.add_argument("--rate-per-1k-chars", type=float, default=0.0,
                   help="Your actual rate in INR per 1k chars; 0 = show formula only")
    p.add_argument("--calls-per-day", type=float, default=1000)
    p.add_argument("--human-cost-per-call", type=float, default=35.0,
                   help="Fully-loaded human telecaller cost per call, INR (assumption, editable)")
    p.add_argument("--latency-file", default="results/latency.json")
    a = p.parse_args()

    tts_per_call = a.chars_per_call / 1000 * a.rate_per_1k_chars
    print(f"Chars/call (agent side): {a.chars_per_call:.0f}")
    if a.rate_per_1k_chars:
        print(f"TTS cost/call: INR {tts_per_call:.2f} | per 1,000 calls: INR {tts_per_call*1000:,.0f}")
        print(f"Human cost/1,000 calls (assumption INR {a.human_cost_per_call}/call): INR {a.human_cost_per_call*1000:,.0f}")
        print(f"Daily TTS spend at {a.calls_per_day:.0f} calls: INR {tts_per_call*a.calls_per_day:,.0f}")
    else:
        print("Rate not supplied - formula: cost/1,000 calls = chars_per_call x rate_per_1k_chars")
        print(f"  = {a.chars_per_call:.0f} x rate. Fill rate from Indus billing, do not guess it in public.")
    if os.path.exists(a.latency_file):
        data = json.load(open(a.latency_file))
        vals = [v for v in (data.values() if isinstance(data, dict) else data) if isinstance(v, (int, float))]
        if vals:
            print(f"Measured latency n={len(vals)} median={statistics.median(vals):.2f}s "
                  f"p90={sorted(vals)[int(len(vals)*0.9)-1]:.2f}s max={max(vals):.2f}s")
    else:
        print("No latency.json yet - run scripts/generate.py first; latency is measured, never claimed.")

if __name__ == "__main__":
    main()
