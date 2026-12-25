"""Generation pipeline (Day 2): render data/scripts.json with Sarvam TTS.

Reads SARVAM_API_KEY from the environment / .env — never hardcode a key.
Outputs land in results/audio/<model>/<line-id>.wav (gitignored) with a
latency log in results/latency.json.
"""
import argparse
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True,
                        help="Model identifier to generate with (latest TTS or baseline)")
    parser.add_argument("--scripts", default=str(ROOT / "data" / "scripts.json"))
    args = parser.parse_args()

    if not os.environ.get("SARVAM_API_KEY"):
        raise SystemExit("Set SARVAM_API_KEY in your environment or .env first.")

    lines = json.loads(pathlib.Path(args.scripts).read_text())["lines"]
    print(f"{len(lines)} lines ready for model={args.model}")
    print("Generation lands Day 2 (26 Dec).")


if __name__ == "__main__":
    main()
