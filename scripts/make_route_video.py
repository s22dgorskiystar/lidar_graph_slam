#!/usr/bin/env python3
import argparse
import csv
import math
import re
from pathlib import Path

import cv2
import numpy as np


def read_map_metadata(path: Path) -> tuple[Path, float, float, float]:
    text = path.read_text(encoding="utf-8")
    image_match = re.search(r"^image:\s*(.+)$", text, re.MULTILINE)
    res_match = re.search(r"^resolution:\s*([-+0-9.eE]+)$", text, re.MULTILINE)
    origin_match = re.search(r"^origin:\s*\[([^\]]+)\]", text, re.MULTILINE)
    if not image_match or not res_match or not origin_match:
        raise ValueError(f"Invalid map YAML: {path}")
    image = (path.parent / image_match.group(1).strip()).resolve()
    origin_values = [float(v.strip()) for v in origin_match.group(1).split(",")]
    return image, float(res_match.group(1)), origin_values[0], origin_values[1]


def load_trajectory(path: Path) -> list[tuple[float, float, float, float]]:
    points = []
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            points.append((
                float(row["t_sec"]),
                float(row["x_m"]),
                float(row["y_m"]),
                float(row["yaw_rad"]),
            ))
    if len(points) < 2:
        raise ValueError("Trajectory has too few points")
    return points


def load_route(route_name: str, start_x: float, start_y: float) -> list[tuple[float, float]]:
    routes = {
        "coverage": [
            (-8.8, -8.2), (-8.8, -5.6), (-8.8, -2.0), (-8.7, 1.6),
            (-8.6, 8.5), (-5.8, 8.5), (-2.0, 7.8), (-2.0, 3.0),
            (-1.0, 1.8), (2.0, 1.8), (2.0, -2.2), (2.0, -7.8),
            (5.0, -7.8), (8.4, -7.4), (8.5, -2.2), (8.7, 1.8),
            (8.8, 4.6), (8.8, 8.6), (6.0, 8.6), (4.0, 9.25),
            (2.2, 8.9), (2.2, 5.8), (8.8, 5.8), (8.8, 2.0),
            (2.0, 2.0), (-1.5, 2.0), (-5.5, 2.0), (-8.6, 2.0),
        ],
        "empty_featureless": [
            (-8.6, -8.6), (-8.6, 8.6), (-5.4, 8.6), (-5.4, -8.6),
            (-2.2, -8.6), (-2.2, 8.6), (1.0, 8.6), (1.0, -8.6),
            (4.2, -8.6), (4.2, 8.6), (7.4, 8.6), (8.6, 7.4),
            (8.6, -8.6), (5.0, -8.6), (2.0, -6.0), (-2.0, -6.0),
            (-5.0, -8.6), (-8.6, -8.6),
        ],
    }
    if route_name not in routes:
        raise ValueError(f"Unknown route: {route_name}. Available: {', '.join(routes)}")
    return [(x - start_x, y - start_y) for x, y in routes[route_name]]


def draw_dashed_line(
    frame: np.ndarray,
    a: tuple[int, int],
    b: tuple[int, int],
    color: tuple[int, int, int],
    thickness: int,
    dash_px: int = 16,
    gap_px: int = 10,
) -> None:
    x0, y0 = a
    x1, y1 = b
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 1:
        return
    ux = dx / length
    uy = dy / length
    pos = 0.0
    while pos < length:
        end = min(pos + dash_px, length)
        p0 = (int(round(x0 + ux * pos)), int(round(y0 + uy * pos)))
        p1 = (int(round(x0 + ux * end)), int(round(y0 + uy * end)))
        cv2.line(frame, p0, p1, color, thickness, lineType=cv2.LINE_AA)
        pos += dash_px + gap_px


def draw_planned_route(frame: np.ndarray, points: list[tuple[int, int]], scale: int) -> None:
    if len(points) < 2:
        return
    thickness = max(2, scale + 1)
    for a, b in zip(points, points[1:]):
        draw_dashed_line(frame, a, b, (40, 40, 225), thickness)
    for point in points:
        cv2.circle(frame, point, max(4, 3 * scale), (35, 35, 190), -1, lineType=cv2.LINE_AA)


def draw_robot(frame: np.ndarray, point: tuple[int, int], yaw: float, scale: int) -> None:
    x, y = point
    radius = max(5, 4 * scale)
    length = max(18, 12 * scale)
    end = (int(round(x + math.cos(yaw) * length)), int(round(y - math.sin(yaw) * length)))
    cv2.circle(frame, (x, y), radius, (0, 170, 80), -1, lineType=cv2.LINE_AA)
    cv2.circle(frame, (x, y), radius + 2, (20, 80, 40), 2, lineType=cv2.LINE_AA)
    cv2.line(frame, (x, y), end, (15, 15, 15), max(2, scale + 1), lineType=cv2.LINE_AA)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--map-yaml", required=True)
    parser.add_argument("--trajectory-csv", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("--scale", type=int, default=2)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--video-seconds", type=float, default=35.0)
    parser.add_argument("--from-sec", type=float, default=None)
    parser.add_argument("--to-sec", type=float, default=None)
    parser.add_argument("--route", default="coverage")
    parser.add_argument("--start-x", type=float, default=-8.2)
    parser.add_argument("--start-y", type=float, default=-8.2)
    args = parser.parse_args()

    image_path, resolution, origin_x, origin_y = read_map_metadata(Path(args.map_yaml))
    gray = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise ValueError(f"Cannot read map image: {image_path}")

    height, width = gray.shape
    scale = max(1, args.scale)
    out_width = width * scale
    out_height = height * scale
    if out_width % 2:
        out_width += 1
    if out_height % 2:
        out_height += 1

    base = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    base = cv2.resize(base, (width * scale, height * scale), interpolation=cv2.INTER_NEAREST)
    if base.shape[1] != out_width or base.shape[0] != out_height:
        base = cv2.copyMakeBorder(
            base,
            0,
            out_height - base.shape[0],
            0,
            out_width - base.shape[1],
            cv2.BORDER_CONSTANT,
            value=(255, 255, 255),
        )

    trajectory = load_trajectory(Path(args.trajectory_csv))
    start_t = trajectory[0][0] if args.from_sec is None else args.from_sec
    end_t = trajectory[-1][0] if args.to_sec is None else args.to_sec
    selected = [p for p in trajectory if start_t <= p[0] <= end_t]
    if len(selected) < 2:
        raise ValueError("Selected time range has too few trajectory points")

    def to_pixel(x_m: float, y_m: float) -> tuple[int, int]:
        px = int(round((x_m - origin_x) / resolution * scale))
        py = int(round((height - 1 - (y_m - origin_y) / resolution) * scale))
        return px, py

    route_pixels = [to_pixel(x, y) for x, y in load_route(args.route, args.start_x, args.start_y)]
    route_layer = base.copy()
    draw_planned_route(route_layer, route_pixels, scale)

    points = [(t, *to_pixel(x, y), yaw) for t, x, y, yaw in selected]
    frame_count = max(2, int(args.fps * args.video_seconds))
    indices = np.linspace(1, len(points) - 1, frame_count).astype(int)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(
        str(output),
        cv2.VideoWriter_fourcc(*"mp4v"),
        args.fps,
        (out_width, out_height),
    )
    if not writer.isOpened():
        raise RuntimeError("Could not open video writer")

    trail = np.zeros_like(base)
    last_drawn = 0
    for idx in indices:
        for j in range(last_drawn + 1, idx + 1):
            _, x0, y0, _ = points[j - 1]
            _, x1, y1, _ = points[j]
            cv2.line(trail, (x0, y0), (x1, y1), (255, 90, 0), max(2, scale + 1), lineType=cv2.LINE_AA)
        last_drawn = max(last_drawn, idx)

        frame = cv2.addWeighted(route_layer, 1.0, trail, 0.95, 0.0)
        t, x, y, yaw = points[idx]
        draw_robot(frame, (x, y), yaw, scale)
        cv2.putText(
            frame,
            f"t = {t - start_t:05.1f} s",
            (18, 34),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (20, 20, 20),
            2,
            cv2.LINE_AA,
        )
        writer.write(frame)

    writer.release()
    print(f"Saved video: {output}")
    print(f"Frames: {frame_count}, fps: {args.fps}, source points: {len(selected)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
