from pathlib import Path
import csv
import math
import re
import struct
import zlib
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\lidar")
RUN_DIR = ROOT / "results" / "intermediate_maps" / "demo180_20260524_201212"
TRAJ_CSV = ROOT / "results" / "trajectory" / "wsl_demo180_trajectory_20260524_201212.csv"
STEM = "map_demo180_20260524_201212"
SCALE = 3


def read_pgm(path: Path) -> tuple[int, int, bytes]:
    with path.open("rb") as f:
        if f.readline().strip() != b"P5":
            raise ValueError(f"Unsupported PGM: {path}")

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
            raise ValueError("Only 8-bit PGM is supported")
        pixels = f.read(width * height)
        return width, height, pixels


def read_map_metadata(path: Path) -> tuple[Path, float, float, float]:
    text = path.read_text(encoding="utf-8")
    image = re.search(r"^image:\s*(.+)$", text, re.MULTILINE)
    resolution = re.search(r"^resolution:\s*([-+0-9.eE]+)$", text, re.MULTILINE)
    origin = re.search(r"^origin:\s*\[([^\]]+)\]", text, re.MULTILINE)
    if not image or not resolution or not origin:
        raise ValueError(f"Invalid map YAML: {path}")
    origin_values = [float(v.strip()) for v in origin.group(1).split(",")]
    return path.parent / image.group(1).strip(), float(resolution.group(1)), origin_values[0], origin_values[1]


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


def draw_disc(pixels: bytearray, width: int, height: int, cx: int, cy: int, radius: int, color: tuple[int, int, int]) -> None:
    r2 = radius * radius
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r2:
                set_pixel(pixels, width, height, x, y, color)


def draw_line(pixels: bytearray, width: int, height: int, a: tuple[int, int], b: tuple[int, int], color: tuple[int, int, int], thickness: int) -> None:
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


def draw_robot_arrow(pixels: bytearray, width: int, height: int, point: tuple[int, int], yaw: float, color: tuple[int, int, int], scale: int) -> None:
    length = 11 * scale
    x, y = point
    end = (int(round(x + math.cos(yaw) * length)), int(round(y - math.sin(yaw) * length)))
    draw_line(pixels, width, height, point, end, color, max(1, scale))
    draw_disc(pixels, width, height, x, y, 3 * scale, color)


def load_trajectory(path: Path) -> list[dict[str, float]]:
    rows = []
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rows.append({
                "t": float(row["t_sec"]),
                "x": float(row["x_m"]),
                "y": float(row["y_m"]),
                "yaw": float(row["yaw_rad"]),
                "v": float(row["linear_x_mps"]),
                "w": float(row["angular_z_rps"]),
            })
    return rows


def first_motion_time(rows: list[dict[str, float]]) -> float:
    for row in rows:
        if abs(row["v"]) > 0.01 or abs(row["w"]) > 0.01:
            return row["t"]
    return rows[0]["t"]


def render_overlay(map_yaml: Path, trajectory: list[dict[str, float]], out: Path) -> None:
    image_path, resolution, origin_x, origin_y = read_map_metadata(map_yaml)
    width, height, gray = read_pgm(image_path)
    out_width = width * SCALE
    out_height = height * SCALE

    pixels = bytearray(out_width * out_height * 3)
    for y in range(height):
        for x in range(width):
            value = gray[y * width + x]
            for yy in range(SCALE):
                for xx in range(SCALE):
                    i = (((y * SCALE + yy) * out_width) + (x * SCALE + xx)) * 3
                    pixels[i:i + 3] = bytes((value, value, value))

    def to_pixel(x_m: float, y_m: float) -> tuple[int, int]:
        px = int(round((x_m - origin_x) / resolution * SCALE))
        py = int(round((height - 1 - (y_m - origin_y) / resolution) * SCALE))
        return px, py

    points = [to_pixel(row["x"], row["y"]) for row in trajectory]
    for a, b in zip(points, points[1:]):
        draw_line(pixels, out_width, out_height, a, b, (0, 92, 255), max(1, SCALE))
    if points:
        draw_disc(pixels, out_width, out_height, *points[0], 5 * SCALE, (0, 170, 60))
        draw_disc(pixels, out_width, out_height, *points[-1], 5 * SCALE, (235, 60, 20))
    step = max(1, len(trajectory) // 10)
    for row in trajectory[::step]:
        draw_robot_arrow(pixels, out_width, out_height, to_pixel(row["x"], row["y"]), row["yaw"], (25, 25, 25), SCALE)

    write_png_rgb(out, out_width, out_height, pixels)


def make_montage(items: list[tuple[str, Path]]) -> Path:
    font_b = r"C:\Windows\Fonts\arialbd.ttf"
    label_font = ImageFont.truetype(font_b, 22)
    small_label_font = ImageFont.truetype(font_b, 18)
    thumb_w, thumb_h = 300, 390
    pad = 24
    label_h = 42
    cols = 4
    rows = 2
    canvas = Image.new("RGB", (cols * thumb_w + (cols + 1) * pad, rows * (thumb_h + label_h) + (rows + 1) * pad), "#f7f9fc")
    d = ImageDraw.Draw(canvas)
    for idx, (label, path) in enumerate(items):
        image = Image.open(path).convert("RGB")
        image.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        col = idx % cols
        row = idx // cols
        x = pad + col * (thumb_w + pad)
        y = pad + row * (thumb_h + label_h + pad)
        d.rounded_rectangle((x, y, x + thumb_w, y + thumb_h + label_h), radius=10, fill="white", outline="#c6d2e0", width=2)
        ix = x + (thumb_w - image.width) // 2
        iy = y + 10 + (thumb_h - image.height) // 2
        canvas.paste(image, (ix, iy))
        if "\n" in label:
            lines = label.split("\n")
            line_y = y + thumb_h + 1
            for line in lines:
                text_width = d.textbbox((0, 0), line, font=small_label_font)[2]
                d.text((x + (thumb_w - text_width) // 2, line_y), line, font=small_label_font, fill="#08245a")
                line_y += 20
        else:
            text_width = d.textbbox((0, 0), label, font=label_font)[2]
            d.text((x + (thumb_w - text_width) // 2, y + thumb_h + 10), label, font=label_font, fill="#08245a")
    out = RUN_DIR / "intermediate_maps_30s_with_trajectory.png"
    canvas.save(out, quality=95)
    return out


def main() -> None:
    rows = load_trajectory(TRAJ_CSV)
    start_t = first_motion_time(rows)
    montage_items = []
    for seconds in [30, 60, 90, 120, 150, 180]:
        cutoff = start_t + seconds
        partial = [row for row in rows if row["t"] <= cutoff]
        map_yaml = RUN_DIR / f"{STEM}_t{seconds:03d}.yaml"
        out = RUN_DIR / f"{STEM}_t{seconds:03d}_trajectory.png"
        render_overlay(map_yaml, partial, out)
        montage_items.append((f"{seconds} с", out))

    montage_items.append(("Финальная карта", RUN_DIR / f"{STEM}_final.png"))
    montage_items.append(("Финальная карта\n+ траектория", RUN_DIR / "final_map_trajectory_demo180_20260524_201212.png"))

    montage = make_montage(montage_items)
    print(montage)


if __name__ == "__main__":
    main()
