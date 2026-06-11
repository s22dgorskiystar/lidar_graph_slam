#!/usr/bin/env python3
import argparse
import math
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path


def parse_vector(text: str | None, count: int) -> list[float]:
    values = [float(part) for part in (text or "").strip().split()]
    while len(values) < count:
        values.append(0.0)
    return values[:count]


def rotate_point(x: float, y: float, yaw: float) -> tuple[float, float]:
    c = math.cos(yaw)
    s = math.sin(yaw)
    return c * x - s * y, s * x + c * y


class Box:
    def __init__(self, cx: float, cy: float, sx: float, sy: float, yaw: float) -> None:
        self.cx = cx
        self.cy = cy
        self.sx = sx
        self.sy = sy
        self.yaw = yaw
        self.c = math.cos(-yaw)
        self.s = math.sin(-yaw)

    def contains(self, x: float, y: float) -> bool:
        dx = x - self.cx
        dy = y - self.cy
        lx = self.c * dx - self.s * dy
        ly = self.s * dx + self.c * dy
        return abs(lx) <= self.sx / 2.0 and abs(ly) <= self.sy / 2.0


class Circle:
    def __init__(self, cx: float, cy: float, radius: float) -> None:
        self.cx = cx
        self.cy = cy
        self.radius = radius

    def contains(self, x: float, y: float) -> bool:
        return (x - self.cx) ** 2 + (y - self.cy) ** 2 <= self.radius ** 2


def load_obstacles(world_path: Path) -> list[object]:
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
                sx, sy, _ = parse_vector(box.text, 3)
                obstacles.append(Box(cx, cy, sx, sy, yaw))
                continue
            cylinder = collision.find("./geometry/cylinder/radius")
            if cylinder is not None:
                obstacles.append(Circle(cx, cy, float(cylinder.text or "0")))
    return obstacles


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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--world", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("--resolution", type=float, default=0.04)
    parser.add_argument("--min-x", type=float, default=-10.4)
    parser.add_argument("--max-x", type=float, default=10.4)
    parser.add_argument("--min-y", type=float, default=-10.4)
    parser.add_argument("--max-y", type=float, default=10.4)
    args = parser.parse_args()

    obstacles = load_obstacles(Path(args.world))
    width = int(round((args.max_x - args.min_x) / args.resolution))
    height = int(round((args.max_y - args.min_y) / args.resolution))
    pixels = bytearray(width * height * 3)

    for py in range(height):
        y = args.max_y - (py + 0.5) * args.resolution
        for px in range(width):
            x = args.min_x + (px + 0.5) * args.resolution
            occupied = any(ob.contains(x, y) for ob in obstacles)
            color = (18, 18, 18) if occupied else (244, 244, 244)
            i = (py * width + px) * 3
            pixels[i:i + 3] = bytes(color)

    write_png_rgb(Path(args.output), width, height, bytes(pixels))
    print(f"Saved top-down SDF map: {args.output}")
    print(f"Obstacles: {len(obstacles)}, size: {width} x {height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
