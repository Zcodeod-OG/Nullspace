"""Command line for the Audio cone prototype.

    python -m audiocone make-test-files [--speech speech.wav] [--out test-sounds]
    python -m audiocone process input.wav output.wav
    python -m audiocone report readings.csv
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import measure, signals, whisper

SR = 48000


def cmd_make_test_files(args: argparse.Namespace) -> None:
    out = Path(args.out)
    preset = whisper.WhisperPreset()
    sources = {"pink-noise": (signals.to_stereo(signals.pink_noise(args.seconds, SR)), SR)}
    if args.speech:
        x, sr = signals.read_wav(args.speech)
        sources["speech"] = (signals.to_stereo(x), sr)
    for name, (x, sr) in sources.items():
        signals.write_wav(out / f"{name}-off.wav", x, sr)
        signals.write_wav(out / f"{name}-whisper.wav", whisper.process(x, sr, preset), sr)
        print(f"wrote {out / (name + '-off.wav')} and {out / (name + '-whisper.wav')}")
    (out / "preset.json").write_text(json.dumps(preset.to_dict(), indent=2) + "\n")
    print(f"wrote {out / 'preset.json'} (the exact settings used)")


def cmd_process(args: argparse.Namespace) -> None:
    x, sr = signals.read_wav(args.input)
    signals.write_wav(args.output, whisper.process(x, sr), sr)
    print(f"wrote {args.output}")


def cmd_report(args: argparse.Namespace) -> None:
    results = measure.summarise(measure.load_readings(args.readings))
    print(measure.report(results, baseline=args.baseline))


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="audiocone")
    sub = p.add_subparsers(required=True)

    m = sub.add_parser("make-test-files", help="write off/whisper versions of test sounds")
    m.add_argument("--speech", help="a WAV of speech to include (optional)")
    m.add_argument("--out", default="test-sounds")
    m.add_argument("--seconds", type=float, default=30.0, help="length of the pink noise")
    m.set_defaults(func=cmd_make_test_files)

    pr = sub.add_parser("process", help="apply whisper mode to any WAV")
    pr.add_argument("input")
    pr.add_argument("output")
    pr.set_defaults(func=cmd_process)

    r = sub.add_parser("report", help="summarise sound-meter readings from a CSV")
    r.add_argument("readings")
    r.add_argument("--baseline", default="off")
    r.set_defaults(func=cmd_report)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
