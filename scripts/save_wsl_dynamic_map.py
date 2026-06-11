#!/usr/bin/env python3
import argparse
import struct
import time
import zlib
from pathlib import Path

import rclpy
from nav_msgs.srv import GetMap


def map_value_to_pgm(value: int) -> int:
    if value < 0:
        return 205
    if value >= 65:
        return 0
    return 254


def write_png_gray(path: Path, width: int, height: int, pixels: bytes) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    rows = bytearray()
    for y in range(height):
        row_start = y * width
        rows.append(0)
        rows.extend(pixels[row_start:row_start + width])

    png = bytearray()
    png.extend(b"\x89PNG\r\n\x1a\n")
    png.extend(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)))
    png.extend(chunk(b"IDAT", zlib.compress(bytes(rows), level=6)))
    png.extend(chunk(b"IEND", b""))
    path.write_bytes(bytes(png))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--prefix", required=True)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--png", action="store_true")
    args = parser.parse_args()

    prefix = Path(args.prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)

    rclpy.init()
    node = rclpy.create_node("save_wsl_dynamic_map")
    client = node.create_client(GetMap, "/slam_toolbox/dynamic_map")

    deadline = time.monotonic() + args.timeout
    while not client.wait_for_service(timeout_sec=1.0):
        if time.monotonic() > deadline:
            node.destroy_node()
            rclpy.shutdown()
            raise TimeoutError("Timed out waiting for /slam_toolbox/dynamic_map")

    future = client.call_async(GetMap.Request())
    while rclpy.ok() and not future.done():
        if time.monotonic() > deadline:
            node.destroy_node()
            rclpy.shutdown()
            raise TimeoutError("Timed out waiting for dynamic map response")
        rclpy.spin_once(node, timeout_sec=0.2)

    response = future.result()
    grid = response.map
    width = grid.info.width
    height = grid.info.height
    resolution = grid.info.resolution
    origin = grid.info.origin.position
    yaw = 0.0

    pgm_path = prefix.with_suffix(".pgm")
    yaml_path = prefix.with_suffix(".yaml")
    png_path = prefix.with_suffix(".png")

    top_down_pixels = bytearray()
    for y in range(height - 1, -1, -1):
        row_start = y * width
        row = grid.data[row_start:row_start + width]
        top_down_pixels.extend(map_value_to_pgm(v) for v in row)

    with pgm_path.open("wb") as pgm:
        pgm.write(f"P5\n# CREATOR: save_wsl_dynamic_map.py\n{width} {height}\n255\n".encode("ascii"))
        pgm.write(bytes(top_down_pixels))

    yaml_path.write_text(
        "\n".join([
            f"image: {pgm_path.name}",
            "mode: trinary",
            f"resolution: {resolution:.6f}",
            f"origin: [{origin.x:.6f}, {origin.y:.6f}, {yaw:.6f}]",
            "negate: 0",
            "occupied_thresh: 0.65",
            "free_thresh: 0.25",
            "",
        ]),
        encoding="utf-8",
    )

    print(f"Saved dynamic map: {pgm_path}")
    print(f"Saved dynamic map metadata: {yaml_path}")
    if args.png:
        write_png_gray(png_path, width, height, bytes(top_down_pixels))
        print(f"Saved dynamic map PNG: {png_path}")
    print(f"Map size: {width} x {height}, resolution: {resolution:.3f} m/pixel")

    node.destroy_node()
    rclpy.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
