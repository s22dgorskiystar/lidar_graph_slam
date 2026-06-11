#!/usr/bin/env python3
import argparse
import csv
import math
from pathlib import Path


def average_angle(values: list[float]) -> float:
    s = sum(math.sin(v) for v in values)
    c = sum(math.cos(v) for v in values)
    return math.atan2(s, c)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--window", type=int, default=17)
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    window = max(1, args.window)
    if window % 2 == 0:
        window += 1
    half = window // 2

    with input_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = rows[0].keys()

    xs = [float(r["x_m"]) for r in rows]
    ys = [float(r["y_m"]) for r in rows]
    yaws = [float(r["yaw_rad"]) for r in rows]

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for i, row in enumerate(rows):
            a = max(0, i - half)
            b = min(len(rows), i + half + 1)
            out = dict(row)
            out["x_m"] = f"{sum(xs[a:b]) / (b - a):.6f}"
            out["y_m"] = f"{sum(ys[a:b]) / (b - a):.6f}"
            out["yaw_rad"] = f"{average_angle(yaws[a:b]):.6f}"
            writer.writerow(out)

    print(f"Saved smoothed trajectory: {output_path}")
    print(f"Window: {window} samples")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
