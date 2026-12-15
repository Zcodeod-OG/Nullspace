"""Turn sound-meter readings into the numbers we care about.

Readings live in a CSV with columns:
    condition,position,db
where condition is e.g. "off" or "whisper", and position is "front" or "side".
Several readings for the same condition and position are averaged.

The key number is the side drop: front dB minus side dB. Bigger is better.
The improvement is how much whisper mode adds to the side drop compared with
the "off" condition.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ConditionResult:
    condition: str
    front_db: float
    side_db: float

    @property
    def side_drop_db(self) -> float:
        return self.front_db - self.side_db


def load_readings(path: str | Path) -> dict[str, dict[str, list[float]]]:
    readings: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            cond = row["condition"].strip()
            pos = row["position"].strip().lower()
            readings[cond][pos].append(float(row["db"]))
    return readings


def summarise(readings: dict[str, dict[str, list[float]]]) -> list[ConditionResult]:
    results = []
    for cond, by_pos in readings.items():
        if not by_pos.get("front") or not by_pos.get("side"):
            raise ValueError(f"condition '{cond}' needs at least one 'front' and one 'side' reading")
        front = sum(by_pos["front"]) / len(by_pos["front"])
        side = sum(by_pos["side"]) / len(by_pos["side"])
        results.append(ConditionResult(cond, front, side))
    return results


def report(results: list[ConditionResult], baseline: str = "off") -> str:
    lines = [f"{'condition':<12}{'front dB':>10}{'side dB':>10}{'side drop':>11}{'vs ' + baseline:>10}"]
    base = next((r for r in results if r.condition == baseline), None)
    for r in results:
        gain = f"{r.side_drop_db - base.side_drop_db:+.1f}" if base else "n/a"
        lines.append(f"{r.condition:<12}{r.front_db:>10.1f}{r.side_db:>10.1f}{r.side_drop_db:>11.1f}{gain:>10}")
    if base is None:
        lines.append(f"(no '{baseline}' condition, so no improvement column)")
    return "\n".join(lines)
