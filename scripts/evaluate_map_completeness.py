#!/usr/bin/env python3
import argparse
import json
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


def read_yaml_metadata(path: Path) -> tuple[Path, float]:
    text = path.read_text(encoding="utf-8")
    image_match = re.search(r"^image:\s*(.+)$", text, re.MULTILINE)
    res_match = re.search(r"^resolution:\s*([-+0-9.eE]+)$", text, re.MULTILINE)
    if not image_match or not res_match:
        raise ValueError(f"Invalid map YAML: {path}")
    return path.parent / image_match.group(1).strip(), float(res_match.group(1))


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


def make_visualization(pixels: bytes, width: int, height: int, scale: int) -> tuple[int, int, bytes]:
    out_w = width * scale
    out_h = height * scale
    out = bytearray(out_w * out_h * 3)
    for y in range(height):
        for x in range(width):
            value = pixels[y * width + x]
            if value == 205:
                color = (235, 80, 80)
            elif value <= 10:
                color = (0, 0, 0)
            else:
                color = (245, 245, 245)
            for yy in range(scale):
                for xx in range(scale):
                    i = (((y * scale + yy) * out_w) + (x * scale + xx)) * 3
                    out[i:i + 3] = bytes(color)
    return out_w, out_h, bytes(out)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--map-yaml", required=True)
    parser.add_argument("--visualization", default="")
    parser.add_argument("--json", default="")
    parser.add_argument("--scale", type=int, default=3)
    args = parser.parse_args()

    pgm_path, resolution = read_yaml_metadata(Path(args.map_yaml))
    width, height, pixels = read_pgm(pgm_path)

    total = width * height
    unknown = sum(1 for p in pixels if p == 205)
    occupied = sum(1 for p in pixels if p <= 10)
    free = total - unknown - occupied
    known = free + occupied

    cell_area = resolution * resolution
    result = {
        "map_yaml": str(Path(args.map_yaml)),
        "map_image": str(pgm_path),
        "width_px": width,
        "height_px": height,
        "resolution_m_per_px": resolution,
        "total_cells": total,
        "known_cells": known,
        "free_cells": free,
        "occupied_cells": occupied,
        "unknown_cells": unknown,
        "known_area_m2": known * cell_area,
        "unknown_area_m2": unknown * cell_area,
        "total_area_m2": total * cell_area,
        "completeness": known / total if total else 0.0,
        "unknown_ratio": unknown / total if total else 0.0,
        "occupied_ratio": occupied / total if total else 0.0,
        "free_ratio": free / total if total else 0.0,
    }

    if args.visualization:
        out_w, out_h, out_pixels = make_visualization(pixels, width, height, max(1, args.scale))
        write_png_rgb(Path(args.visualization), out_w, out_h, out_pixels)
        result["visualization"] = args.visualization

    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"Map: {width} x {height}, resolution {resolution:.3f} m/pixel")
    print(f"Completeness: {result['completeness'] * 100:.2f}%")
    print(f"Known cells: {known} / {total}")
    print(f"Unknown cells: {unknown} / {total}")
    print(f"Known area: {result['known_area_m2']:.2f} m^2")
    print(f"Unknown area: {result['unknown_area_m2']:.2f} m^2")
    print(f"Occupied cells: {occupied}")
    print(f"Free cells: {free}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
