"""Draw the Tanzir AI Studio icon and write a multi-size Windows .ico.

Pure standard library: the shapes are signed-distance fields rendered with
2x2 supersampling, and each size is encoded as a PNG and wrapped in an ICO
container. No image library, no network, no build tool.

    python scripts/make-icon.py
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "desktop" / "assets" / "studio.ico"
SIZES = (16, 24, 32, 48, 64, 128, 256)

VIOLET = (0x8B, 0x4D, 0xFF)
MAGENTA = (0xFF, 0x47, 0xAD)
CYAN = (0x1F, 0xD8, 0xFF)
INK = (0x0A, 0x06, 0x18)


def lerp(a: tuple[float, float, float], b: tuple[float, float, float], t: float):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def gradient(t: float):
    if t < 0.55:
        return lerp(VIOLET, MAGENTA, t / 0.55)
    return lerp(MAGENTA, CYAN, (t - 0.55) / 0.45)


def sd_round_rect(px: float, py: float, cx: float, cy: float, hw: float, hh: float, r: float) -> float:
    dx = abs(px - cx) - (hw - r)
    dy = abs(py - cy) - (hh - r)
    ox = max(dx, 0.0)
    oy = max(dy, 0.0)
    return math.hypot(ox, oy) + min(max(dx, dy), 0.0) - r


def coverage(distance: float, scale: float) -> float:
    return min(1.0, max(0.0, 0.5 - distance * scale))


def render(size: int) -> list[tuple[int, int, int, int]]:
    """Return RGBA pixels for one icon size."""
    s = float(size)
    radius = s * 0.235
    cx = cy = s / 2.0
    hw = hh = s / 2.0 - s * 0.02

    # three signal bars, bottom-aligned inside the tile
    bar_w = s * 0.145
    gap = s * 0.085
    base = s * 0.715
    heights = (s * 0.32, s * 0.465, s * 0.235)
    xs = [s / 2.0 + (i - 1) * (bar_w + gap) for i in range(3)]

    pixels: list[tuple[int, int, int, int]] = []
    sub = 2
    step = 1.0 / sub

    for y in range(size):
        for x in range(size):
            tile = 0.0
            bars = 0.0
            for sy in range(sub):
                for sx in range(sub):
                    px = x + (sx + 0.5) * step
                    py = y + (sy + 0.5) * step
                    tile += coverage(sd_round_rect(px, py, cx, cy, hw, hh, radius), s)
                    here = 0.0
                    for index, bx in enumerate(xs):
                        half_h = heights[index] / 2.0
                        bar_cy = base - half_h
                        dist = sd_round_rect(
                            px, py, bx, bar_cy, bar_w / 2.0, half_h, bar_w * 0.42
                        )
                        here = max(here, coverage(dist, s))
                    bars += here
            samples = sub * sub
            tile /= samples
            bars = min(tile, bars / samples)

            t = (x + y) / (2.0 * size)
            r, g, b = gradient(t)
            if bars > 0:
                r = r * (1 - bars) + INK[0] * bars
                g = g * (1 - bars) + INK[1] * bars
                b = b * (1 - bars) + INK[2] * bars

            alpha = int(round(min(1.0, tile) * 255))
            pixels.append((int(round(r)), int(round(g)), int(round(b)), alpha))
    return pixels


def png_bytes(size: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    raw = bytearray()
    for y in range(size):
        raw.append(0)  # filter: none
        for x in range(size):
            raw.extend(pixels[y * size + x])

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main() -> int:
    images = []
    for size in SIZES:
        images.append((size, png_bytes(size, render(size))))
        print(f"rendered {size}x{size}")

    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    payload = b""
    for size, data in images:
        dim = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset)
        payload += data
        offset += len(data)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(header + entries + payload)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
