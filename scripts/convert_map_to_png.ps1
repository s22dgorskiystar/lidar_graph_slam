param(
    [string]$InputPath = "D:\lidar\maps\room1.pgm",
    [string]$OutputPath = ""
)

if (-not (Test-Path -LiteralPath $InputPath)) {
    throw "Map image not found: $InputPath"
}

if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    $OutputPath = [System.IO.Path]::ChangeExtension($InputPath, ".bmp")
}

$code = @'
from pathlib import Path
import struct
import sys

src = Path(sys.argv[1])
dst = Path(sys.argv[2])

with src.open('rb') as f:
    magic = f.readline().strip()
    if magic != b'P5':
        raise SystemExit(f'Unsupported PGM format: {magic!r}')

    def next_token():
        while True:
            line = f.readline()
            if not line:
                raise SystemExit('Unexpected EOF in PGM header')
            line = line.strip()
            if not line or line.startswith(b'#'):
                continue
            return line

    dims = next_token().split()
    if len(dims) != 2:
        raise SystemExit('Invalid PGM size header')
    width, height = map(int, dims)
    maxval = int(next_token())
    if maxval > 255:
        raise SystemExit('Only 8-bit PGM is supported')
    pixels = f.read(width * height)
    if len(pixels) != width * height:
        raise SystemExit('PGM payload is truncated')

row_stride = (width * 3 + 3) & ~3
pixel_array_size = row_stride * height
file_size = 14 + 40 + pixel_array_size

with dst.open('wb') as f:
    f.write(b'BM')
    f.write(struct.pack('<IHHI', file_size, 0, 0, 14 + 40))
    f.write(struct.pack('<IIIHHIIIIII',
        40, width, height, 1, 24, 0, pixel_array_size,
        2835, 2835, 0, 0
    ))

    for y in range(height - 1, -1, -1):
        row = pixels[y * width:(y + 1) * width]
        rgb = bytearray()
        for value in row:
            rgb.extend((value, value, value))
        rgb.extend(b'\x00' * (row_stride - width * 3))
        f.write(rgb)

print(dst)
'@

python -c $code $InputPath $OutputPath
