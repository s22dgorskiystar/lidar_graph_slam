#!/usr/bin/env python3
import argparse
import csv
import math
import re
import struct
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


def read_map_metadata(path: Path) -> tuple[Path, float, float, float]:
    text = path.read_text(encoding="utf-8")
    image_match = re.search(r"^image:\s*(.+)$", text, re.MULTILINE)
    res_match = re.search(r"^resolution:\s*([-+0-9.eE]+)$", text, re.MULTILINE)
    origin_match = re.search(r"^origin:\s*\[([^\]]+)\]", text, re.MULTILINE)
    if not image_match or not res_match or not origin_match:
        raise ValueError(f"Invalid map YAML: {path}")
    image = (path.parent / image_match.group(1).strip()).resolve()
    resolution = float(res_match.group(1))
    origin_values = [float(v.strip()) for v in origin_match.group(1).split(",")]
    return image, resolution, origin_values[0], origin_values[1]


def write_png_rgb(path: Path, width: int, height: int, pixels: bytearray) -> None:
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


def set_pixel(pixels: bytearray, width: int, height: int, x: int, y: int, color: tuple[int, int, int]) -> None:
    if 0 <= x < width and 0 <= y < height:
        i = (y * width + x) * 3
        pixels[i:i + 3] = bytes(color)


def draw_disc(
    pixels: bytearray,
    width: int,
    height: int,
    cx: int,
    cy: int,
    radius: int,
    color: tuple[int, int, int],
) -> None:
    r2 = radius * radius
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r2:
                set_pixel(pixels, width, height, x, y, color)


def draw_line(
    pixels: bytearray,
    width: int,
    height: int,
    a: tuple[int, int],
    b: tuple[int, int],
    color: tuple[int, int, int],
    thickness: int,
) -> None:
    x0, y0 = a
    x1, y1 = b
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        draw_disc(pixels, width, height, x0, y0, thickness, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def load_trajectory(path: Path) -> list[tuple[float, float, float]]:
    points = []
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            points.append((float(row["x_m"]), float(row["y_m"]), float(row["yaw_rad"])))
    return points


def draw_robot_arrow(
    pixels: bytearray,
    width: int,
    height: int,
    point: tuple[int, int],
    yaw: float,
    color: tuple[int, int, int],
    scale: int,
) -> None:
    length = 11 * scale
    x, y = point
    end = (int(round(x + math.cos(yaw) * length)), int(round(y - math.sin(yaw) * length)))
    draw_line(pixels, width, height, point, end, color, max(1, scale))
    draw_disc(pixels, width, height, x, y, 3 * scale, color)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--map-yaml", required=True)
    parser.add_argument("--trajectory-csv", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("--scale", type=int, default=3)
    args = parser.parse_args()

    image_path, resolution, origin_x, origin_y = read_map_metadata(Path(args.map_yaml))
    width, height, gray = read_pgm(image_path)
    scale = max(1, args.scale)
    out_width = width * scale
    out_height = height * scale

    pixels = bytearray(out_width * out_height * 3)
    for y in range(height):
        for x in range(width):
            value = gray[y * width + x]
            for yy in range(scale):
                for xx in range(scale):
                    i = (((y * scale + yy) * out_width) + (x * scale + xx)) * 3
                    pixels[i:i + 3] = bytes((value, value, value))

    trajectory = load_trajectory(Path(args.trajectory_csv))
    if len(trajectory) < 2:
        raise ValueError("Trajectory has too few points")

    def to_pixel(x_m: float, y_m: float) -> tuple[int, int]:
        px = int(round((x_m - origin_x) / resolution * scale))
        py = int(round((height - 1 - (y_m - origin_y) / resolution) * scale))
        return px, py

    pixel_points = [to_pixel(x, y) for x, y, _ in trajectory]
    for a, b in zip(pixel_points, pixel_points[1:]):
        draw_line(pixels, out_width, out_height, a, b, (0, 92, 255), max(1, scale))

    draw_disc(pixels, out_width, out_height, *pixel_points[0], 5 * scale, (0, 170, 60))
    draw_disc(pixels, out_width, out_height, *pixel_points[-1], 5 * scale, (235, 60, 20))
    step = max(1, len(trajectory) // 12)
    for x_m, y_m, yaw in trajectory[::step]:
        draw_robot_arrow(pixels, out_width, out_height, to_pixel(x_m, y_m), yaw, (25, 25, 25), scale)

    write_png_rgb(Path(args.output), out_width, out_height, pixels)
    print(f"Saved map with trajectory: {args.output}")
    print(f"Trajectory points: {len(trajectory)}")
    print(f"Map: {width} x {height}, resolution: {resolution:.3f} m/pixel")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
