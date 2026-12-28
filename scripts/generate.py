#!/usr/bin/env python3
"""Generate TTS clips for the Hinglish telecaller bake-off.

Two arms, same lines, same request shape:
  baseline : public Bulbul baseline (model/speaker from config defaults)
  latest   : Sarvam's latest TTS model (Beta Testers early access).
             Its model id + speaker come ONLY from environment config
             (SARVAM_LATEST_MODEL / SARVAM_LATEST_SPEAKER) — never
             hardcoded or committed to this public repo.

API (public docs, docs.sarvam.ai): POST https://api.sarvam.ai/text-to-speech
  header: api-subscription-key: <SARVAM_API_KEY>
  body:   text, language_code, model, speaker, speech_sample_rate,
          output_audio_codec, enable_preprocessing
  resp:   JSON {request_id, audios: [base64, ...]}

Usage:
  python scripts/generate.py --dry-run            # validate, no key, no spend
  python scripts/generate.py --arm both           # needs SARVAM_API_KEY (+ latest config)
  python scripts/generate.py --arm baseline --limit 3

Outputs: results/audio/<arm>/line-<id>.wav  (gitignored)
         results/latency.json               (per-clip timing, publishable)
         results/manifest.json              (blind A/B manifest for the player)
"""
import argparse
import base64
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from normalise import normalise  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENDPOINT = "https://api.sarvam.ai/text-to-speech"
MAX_CHARS = 2500  # REST limit per public docs


def load_dotenv() -> None:
    env = ROOT / ".env"
    if not env.exists():
        return
    for raw in env.read_text().splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def arm_config(arm: str) -> dict:
    if arm == "baseline":
        return {
            "model": os.environ.get("SARVAM_BASELINE_MODEL", "bulbul:v3"),
            "speaker": os.environ.get("SARVAM_BASELINE_SPEAKER", "priya"),
        }
    return {  # latest: config only, no public name in code
        "model": os.environ.get("SARVAM_LATEST_MODEL", ""),
        "speaker": os.environ.get("SARVAM_LATEST_SPEAKER", ""),
    }


def language_for(line: dict) -> str:
    return line.get("language_code", "hi-IN")


def build_payload(line: dict, cfg: dict, sample_rate: int,
                  use_normalise: bool = False) -> dict:
    return {
        "text": normalise(line["text"]) if use_normalise else line["text"],
        "language_code": language_for(line),
        "model": cfg["model"],
        "speaker": cfg["speaker"],
        "speech_sample_rate": sample_rate,
        "output_audio_codec": "wav",
        "enable_preprocessing": True,
    }


def validate(lines: list, arms: list, sample_rate: int,
             use_normalise: bool = False) -> list:
    problems = []
    ids = [l.get("id") for l in lines]
    if len(ids) != len(set(ids)):
        problems.append("duplicate line ids")
    for line in lines:
        if not line.get("text", "").strip():
            problems.append(f"line {line.get('id')}: empty text")
        elif len(line["text"]) > MAX_CHARS:
            problems.append(f"line {line['id']}: {len(line['text'])} chars > {MAX_CHARS}")
        if language_for(line) not in {"hi-IN", "pa-IN", "en-IN"}:
            problems.append(f"line {line['id']}: unexpected language {language_for(line)}")
    for arm in arms:
        cfg = arm_config(arm)
        for line in lines:
            json.dumps(build_payload(line, cfg, sample_rate, use_normalise))
    return problems


def synth(payload: dict, api_key: str) -> tuple:
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode(),
        headers={"api-subscription-key": api_key, "Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from e
    elapsed = time.perf_counter() - t0
    audios = body.get("audios") or []
    if not audios:
        raise RuntimeError(f"no audios in response: {str(body)[:400]}")
    return base64.b64decode(audios[0]), elapsed, body.get("request_id")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--arm", choices=["baseline", "latest", "both"], default="both")
    p.add_argument("--scripts", default=str(ROOT / "data" / "scripts.json"))
    p.add_argument("--stress", action="store_true", help="also include data/stress.json")
    p.add_argument("--trap", action="store_true",
                   help="also include data/trap.json (Telecaller Trap lines)")
    p.add_argument("--normalise", action="store_true",
                   help="spoken-form text normalisation (docs/pronunciation-fixes.md)")
    p.add_argument("--limit", type=int, default=0, help="only first N lines (smoke test)")
    p.add_argument("--sample-rate", type=int, default=22050,
                   choices=[8000, 16000, 22050, 24000, 32000, 44100, 48000])
    p.add_argument("--dry-run", action="store_true",
                   help="validate scripts + payloads; no key needed, nothing spent")
    p.add_argument("--force", action="store_true", help="regenerate existing clips")
    args = p.parse_args()

    load_dotenv()
    lines = json.loads(pathlib.Path(args.scripts).read_text())["lines"]
    if args.stress:
        lines += json.loads((ROOT / "data" / "stress.json").read_text())["lines"]
    if args.trap:
        lines += json.loads((ROOT / "data" / "trap.json").read_text())["lines"]
    if args.limit:
        lines = lines[: args.limit]
    arms = ["baseline", "latest"] if args.arm == "both" else [args.arm]

    problems = validate(lines, arms, args.sample_rate, args.normalise)
    if problems:
        print("VALIDATION FAILED:")
        for x in problems:
            print(" -", x)
        return 1
    total_chars = sum(len(l["text"]) for l in lines)
    print(f"{len(lines)} lines, {total_chars} chars, arms={arms}, "
          f"requests={len(lines) * len(arms)}")

    if args.dry_run:
        for arm in arms:
            cfg = arm_config(arm)
            if arm == "baseline":
                label = cfg["model"]
            else:
                label = "<from SARVAM_LATEST_MODEL>" if cfg["model"] else "<unset: set SARVAM_LATEST_MODEL>"
            print(f"  {arm}: model={label} speaker={'set' if cfg['speaker'] else 'UNSET'}")
            sample = json.dumps(build_payload(lines[0], cfg, args.sample_rate, args.normalise), ensure_ascii=False)
            print(f"    sample payload: {sample[:220]}...")
        print("DRY RUN OK — no API calls made, no credits spent.")
        return 0

    api_key = os.environ.get("SARVAM_API_KEY", "")
    if not api_key:
        print("Set SARVAM_API_KEY in .env (copy .env.example) — never commit it.")
        return 2
    for arm in arms:
        cfg = arm_config(arm)
        if not cfg["model"] or not cfg["speaker"]:
            print(f"{arm}: set SARVAM_{arm.upper()}_MODEL and SARVAM_{arm.upper()}_SPEAKER in .env")
            return 2

    latency, manifest = [], []
    for arm in arms:
        cfg = arm_config(arm)
        out_dir = ROOT / "results" / "audio" / arm
        out_dir.mkdir(parents=True, exist_ok=True)
        for line in lines:
            out = out_dir / f"line-{line['id']:02d}.wav"
            if out.exists() and not args.force:
                print(f"skip {arm} line {line['id']} (exists)")
                continue
            audio, elapsed, req_id = synth(
                build_payload(line, cfg, args.sample_rate, args.normalise), api_key)
            out.write_bytes(audio)
            latency.append({"arm": arm, "line_id": line["id"],
                            "category": line.get("category"),
                            "chars": len(line["text"]),
                            "seconds": round(elapsed, 3),
                            "bytes": len(audio), "request_id": req_id})
            print(f"{arm} line {line['id']:02d}: {elapsed:.2f}s, {len(audio)} bytes")
    for line in lines:
        manifest.append({"line_id": line["id"], "category": line.get("category"),
                         "text": line["text"],
                         "baseline": f"audio/baseline/line-{line['id']:02d}.wav",
                         "latest": f"audio/latest/line-{line['id']:02d}.wav"})
    (ROOT / "results" / "latency.json").write_text(json.dumps(latency, indent=2))
    (ROOT / "results" / "manifest.json").write_text(
        json.dumps({"lines": manifest}, indent=2, ensure_ascii=False))
    print(f"Done. {len(latency)} clips generated; latency + manifest written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
