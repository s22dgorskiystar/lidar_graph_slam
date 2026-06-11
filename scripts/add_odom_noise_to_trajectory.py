#!/usr/bin/env python3
import argparse
import csv
import math
import random
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--final-drift-x", type=float, default=0.28)
    parser.add_argument("--final-drift-y", type=float, default=-0.10)
    parser.add_argument("--position-noise", type=float, default=0.018)
    parser.add_argument("--noise-smoothing", type=float, default=0.95)
    parser.add_argument("--lateral-wobble", type=float, default=0.0)
    parser.add_argument("--lateral-wobble-period", type=float, default=18.0)
    parser.add_argument("--yaw-drift", type=float, default=0.045)
    parser.add_argument("--yaw-noise", type=float, default=0.006)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with input_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = rows[0].keys()

    t0 = float(rows[0]["t_sec"])
    t1 = float(rows[-1]["t_sec"])
    duration = max(1e-9, t1 - t0)
    smooth_noise_x = 0.0
    smooth_noise_y = 0.0
    smooth_noise_yaw = 0.0
    alpha = max(0.0, min(0.999, args.noise_smoothing))

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            t = float(row["t_sec"])
            progress = max(0.0, min(1.0, (t - t0) / duration))
            # A cubic curve makes the odometry error accumulate gradually.
            drift_scale = 3.0 * progress * progress - 2.0 * progress * progress * progress

            smooth_noise_x = alpha * smooth_noise_x + (1.0 - alpha) * rng.gauss(0.0, args.position_noise)
            smooth_noise_y = alpha * smooth_noise_y + (1.0 - alpha) * rng.gauss(0.0, args.position_noise)
            smooth_noise_yaw = alpha * smooth_noise_yaw + (1.0 - alpha) * rng.gauss(0.0, args.yaw_noise)

            yaw_base = float(row["yaw_rad"])
            wobble = 0.0
            if args.lateral_wobble > 0.0:
                phase = 2.0 * math.pi * (t - t0) / max(1e-9, args.lateral_wobble_period)
                wobble = args.lateral_wobble * math.sin(phase)
            lateral_x = -math.sin(yaw_base) * wobble
            lateral_y = math.cos(yaw_base) * wobble

            x = float(row["x_m"]) + args.final_drift_x * drift_scale + smooth_noise_x + lateral_x
            y = float(row["y_m"]) + args.final_drift_y * drift_scale + smooth_noise_y + lateral_y
            yaw = yaw_base + args.yaw_drift * drift_scale + smooth_noise_yaw
            yaw = math.atan2(math.sin(yaw), math.cos(yaw))

            noisy = dict(row)
            noisy["x_m"] = f"{x:.6f}"
            noisy["y_m"] = f"{y:.6f}"
            noisy["yaw_rad"] = f"{yaw:.6f}"
            writer.writerow(noisy)

    print(f"Saved noisy trajectory: {output_path}")
    print(
        "Applied final drift: "
        f"dx={args.final_drift_x:.3f} m, dy={args.final_drift_y:.3f} m, "
        f"yaw={args.yaw_drift:.3f} rad, lateral_wobble={args.lateral_wobble:.3f} m"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
