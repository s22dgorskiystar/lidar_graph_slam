#!/usr/bin/env python3
import argparse
import json
import math
import re
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path


def read_pgm(path: Path) -> tuple[int, int, bytes]:
    with path.open("rb") as f:
        if f.readline().strip() != b"P5":
            raise ValueError(f"Unsupported PGM format: {path}")

        def token() -> bytes:
            while True:
                line = f.readline()
                if not line:
                    raise ValueError("Unexpected EOF in PGM header")
                line = line.strip()
                if line and not line.startswith(b"#"):
                    return line

        width, height = map(int, token().split())
        maxval = int(token())
        if maxval > 255:
            raise ValueError("Only 8-bit PGM files are supported")
        pixels = f.read(width * height)
        if len(pixels) != width * height:
            raise ValueError("PGM payload is truncated")
        return width, height, pixels


def read_yaml_metadata(path: Path) -> tuple[Path, float, float, float]:
    text = path.read_text(encoding="utf-8")
    image_match = re.search(r"^image:\s*(.+)$", text, re.MULTILINE)
    res_match = re.search(r"^resolution:\s*([-+0-9.eE]+)$", text, re.MULTILINE)
    origin_match = re.search(r"^origin:\s*\[([^\]]+)\]", text, re.MULTILINE)
    if not image_match or not res_match or not origin_match:
        raise ValueError(f"Invalid map YAML: {path}")
    origin_values = [float(v.strip()) for v in origin_match.group(1).split(",")]
    return path.parent / image_match.group(1).strip(), float(res_match.group(1)), origin_values[0], origin_values[1]


def parse_vector(text: str, count: int) -> list[float]:
    values = [float(part) for part in text.strip().split()]
    while len(values) < count:
        values.append(0.0)
    return values[:count]


def rotate_point(x: float, y: float, yaw: float) -> tuple[float, float]:
    c = math.cos(yaw)
    s = math.sin(yaw)
    return c * x - s * y, s * x + c * y


class BoxObstacle:
    def __init__(self, cx: float, cy: float, sx: float, sy: float, yaw: float) -> None:
        self.cx = cx
        self.cy = cy
        self.sx = sx
        self.sy = sy
        self.yaw = yaw
        self.cos_yaw = math.cos(-yaw)
        self.sin_yaw = math.sin(-yaw)

    def contains(self, x: float, y: float) -> bool:
        dx = x - self.cx
        dy = y - self.cy
        local_x = self.cos_yaw * dx - self.sin_yaw * dy
        local_y = self.sin_yaw * dx + self.cos_yaw * dy
        return abs(local_x) <= self.sx / 2.0 and abs(local_y) <= self.sy / 2.0


class CircleObstacle:
    def __init__(self, cx: float, cy: float, radius: float) -> None:
        self.cx = cx
        self.cy = cy
        self.radius = radius

    def contains(self, x: float, y: float) -> bool:
        return (x - self.cx) ** 2 + (y - self.cy) ** 2 <= self.radius ** 2


def load_ground_truth_obstacles(world_path: Path) -> list[object]:
    root = ET.parse(world_path).getroot()
    obstacles: list[object] = []
    for model in root.findall(".//world/model"):
        model_name = model.attrib.get("name", "")
        if model_name in {"floor", "start_marker"}:
            continue
        model_pose = parse_vector(model.findtext("pose", "0 0 0 0 0 0"), 6)
        model_x, model_y, model_yaw = model_pose[0], model_pose[1], model_pose[5]
        for collision in model.findall(".//collision"):
            pose = parse_vector(collision.findtext("pose", "0 0 0 0 0 0"), 6)
            rx, ry = rotate_point(pose[0], pose[1], model_yaw)
            cx = model_x + rx
            cy = model_y + ry
            yaw = model_yaw + pose[5]
            box = collision.find("./geometry/box/size")
            if box is not None:
                sx, sy, _ = parse_vector(box.text or "", 3)
                obstacles.append(BoxObstacle(cx, cy, sx, sy, yaw))
                continue
            cylinder = collision.find("./geometry/cylinder/radius")
            if cylinder is not None:
                obstacles.append(CircleObstacle(cx, cy, float(cylinder.text or "0")))
    return obstacles


def dilate(mask: list[bool], width: int, height: int, radius: int) -> list[bool]:
    if radius <= 0:
        return mask[:]
    offsets = []
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= radius * radius:
                offsets.append((dx, dy))
    out = [False] * len(mask)
    for y in range(height):
        row = y * width
        for x in range(width):
            if not mask[row + x]:
                continue
            for dx, dy in offsets:
                xx = x + dx
                yy = y + dy
                if 0 <= xx < width and 0 <= yy < height:
                    out[yy * width + xx] = True
    return out


def write_png_rgb(path: Path, width: int, height: int, pixels: bytes) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    rows = bytearray()
    stride = width * 3
    for y in range(height):
        rows.append(0)
        rows.extend(pixels[y * stride:(y + 1) * stride])
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png.extend(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)))
    png.extend(chunk(b"IDAT", zlib.compress(bytes(rows), level=6)))
    png.extend(chunk(b"IEND", b""))
    path.write_bytes(bytes(png))


def render_accuracy_visual(
    path: Path,
    pixels: bytes,
    slam_occupied: list[bool],
    slam_unknown: list[bool],
    gt_occupied: list[bool],
    gt_dilated: list[bool],
    slam_dilated: list[bool],
    width: int,
    height: int,
    scale: int,
) -> None:
    out_w = width * scale
    out_h = height * scale
    out = bytearray(out_w * out_h * 3)
    for y in range(height):
        for x in range(width):
            i = y * width + x
            if slam_occupied[i] and gt_dilated[i]:
                color = (0, 160, 70)      # true positive
            elif slam_occupied[i] and not gt_dilated[i]:
                color = (30, 95, 240)     # false positive
            elif gt_occupied[i] and not slam_dilated[i]:
                color = (230, 50, 45)     # false negative
            elif slam_unknown[i]:
                color = (205, 205, 205)   # unknown
            else:
                value = pixels[i]
                color = (value, value, value)

            for yy in range(scale):
                for xx in range(scale):
                    out_i = (((y * scale + yy) * out_w) + (x * scale + xx)) * 3
                    out[out_i:out_i + 3] = bytes(color)
    write_png_rgb(path, out_w, out_h, bytes(out))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--map-yaml", required=True)
    parser.add_argument("--world", required=True)
    parser.add_argument("--start-x", type=float, default=-8.2)
    parser.add_argument("--start-y", type=float, default=-8.2)
    parser.add_argument("--tolerance-cells", type=int, default=2)
    parser.add_argument("--visualization", default="")
    parser.add_argument("--json", default="")
    parser.add_argument("--scale", type=int, default=3)
    args = parser.parse_args()

    pgm_path, resolution, origin_x, origin_y = read_yaml_metadata(Path(args.map_yaml))
    width, height, pixels = read_pgm(pgm_path)
    obstacles = load_ground_truth_obstacles(Path(args.world))

    gt_occupied = [False] * (width * height)
    slam_occupied = [False] * (width * height)
    slam_unknown = [False] * (width * height)

    for py in range(height):
        y_map = origin_y + (height - 1 - py + 0.5) * resolution
        world_y = y_map + args.start_y
        for px in range(width):
            x_map = origin_x + (px + 0.5) * resolution
            world_x = x_map + args.start_x
            i = py * width + px
            gt_occupied[i] = any(ob.contains(world_x, world_y) for ob in obstacles)
            slam_occupied[i] = pixels[i] <= 10
            slam_unknown[i] = pixels[i] == 205

    gt_dilated = dilate(gt_occupied, width, height, args.tolerance_cells)
    slam_dilated = dilate(slam_occupied, width, height, args.tolerance_cells)

    tp_precision = sum(1 for i in range(len(pixels)) if slam_occupied[i] and gt_dilated[i])
    fp = sum(1 for i in range(len(pixels)) if slam_occupied[i] and not gt_dilated[i])
    tp_recall = sum(1 for i in range(len(pixels)) if gt_occupied[i] and slam_dilated[i])
    fn = sum(1 for i in range(len(pixels)) if gt_occupied[i] and not slam_dilated[i])

    precision = tp_precision / (tp_precision + fp) if (tp_precision + fp) else 0.0
    recall = tp_recall / (tp_recall + fn) if (tp_recall + fn) else 0.0
    f1 = 2.0 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    iou = tp_recall / (tp_recall + fp + fn) if (tp_recall + fp + fn) else 0.0

    known_indices = [i for i, unk in enumerate(slam_unknown) if not unk]
    exact_correct_known = sum(
        1 for i in known_indices
        if (slam_occupied[i] and gt_occupied[i]) or ((not slam_occupied[i]) and (not gt_occupied[i]))
    )
    known_accuracy = exact_correct_known / len(known_indices) if known_indices else 0.0

    result = {
        "map_yaml": args.map_yaml,
        "world": args.world,
        "width_px": width,
        "height_px": height,
        "resolution_m_per_px": resolution,
        "tolerance_cells": args.tolerance_cells,
        "tolerance_m": args.tolerance_cells * resolution,
        "ground_truth_occupied_cells": sum(gt_occupied),
        "slam_occupied_cells": sum(slam_occupied),
        "slam_unknown_cells": sum(slam_unknown),
        "true_positive_for_precision": tp_precision,
        "true_positive_for_recall": tp_recall,
        "false_positive": fp,
        "false_negative": fn,
        "occupancy_precision": precision,
        "occupancy_recall": recall,
        "occupancy_f1": f1,
        "occupancy_iou": iou,
        "known_cell_accuracy_exact": known_accuracy,
    }

    if args.visualization:
        render_accuracy_visual(
            Path(args.visualization),
            pixels,
            slam_occupied,
            slam_unknown,
            gt_occupied,
            gt_dilated,
            slam_dilated,
            width,
            height,
            max(1, args.scale),
        )
        result["visualization"] = args.visualization
    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"Map: {width} x {height}, resolution {resolution:.3f} m/pixel")
    print(f"Tolerance: {args.tolerance_cells} cells = {args.tolerance_cells * resolution:.2f} m")
    print(f"Ground truth occupied cells: {result['ground_truth_occupied_cells']}")
    print(f"SLAM occupied cells: {result['slam_occupied_cells']}")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Recall: {recall * 100:.2f}%")
    print(f"F1-score: {f1 * 100:.2f}%")
    print(f"IoU: {iou * 100:.2f}%")
    print(f"Known-cell exact accuracy: {known_accuracy * 100:.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
