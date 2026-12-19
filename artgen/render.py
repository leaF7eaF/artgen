"""输出渲染：SVG 线条、PNG 线条光栅、PNG 像素缓冲（纯标准库）。"""
import struct
import zlib
from pathlib import Path

from .palettes import hex2rgb


def _ensure_parent(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def write_text(path, text):
    _ensure_parent(path)
    Path(path).write_text(text, encoding="utf-8")


def write_bytes(path, data):
    _ensure_parent(path)
    Path(path).write_bytes(data)


def svg_document(w, h, bg, elements):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        % (w, h, w, h),
        '<rect width="%d" height="%d" fill="%s"/>' % (w, h, bg),
    ]
    parts.extend(elements)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def write_svg(path, w, h, segs, bg, op=1.0, lw=1.0):
    els = []
    for pts, color in segs:
        d = "M" + " L".join("%.0f %.0f" % p for p in pts)
        els.append(
            '<path d="%s" fill="none" stroke="%s" stroke-opacity="%.2f" '
            'stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round"/>'
            % (d, color, op, lw)
        )
    write_text(path, svg_document(w, h, bg, els))


def _png_chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))


def encode_png(w, h, rgb):
    stride = w * 3
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + _png_chunk(b"IEND", b"")
    )


def write_png_rgb(path, w, h, rgb):
    write_bytes(path, encode_png(w, h, rgb))


def write_png_lines(path, w, h, segs, bg, op=1.0, lw=1.0):
    """把线段光栅化到 RGB 像素缓冲（Bresenham + 圆形笔刷），用于预览图。"""
    bgh = hex2rgb(bg)
    fb = bytearray(w * h * 3)
    for i in range(0, len(fb), 3):
        fb[i:i + 3] = bytes(bgh)

    def blend(c):
        return bytes(int(bgh[k] * (1 - op) + c[k] * op) for k in range(3))

    def plot(x, y, col):
        if 0 <= x < w and 0 <= y < h:
            i = (y * w + x) * 3
            fb[i:i + 3] = col

    r = max(1, int(round(lw / 2)))
    for pts, c in segs:
        col = blend(hex2rgb(c))
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            x0, y0, x1, y1 = int(ax), int(ay), int(bx), int(by)
            dx, dy = abs(x1 - x0), -abs(y1 - y0)
            sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
            err = dx + dy
            while True:
                for ox in range(-r, r + 1):
                    for oy in range(-r, r + 1):
                        plot(x0 + ox, y0 + oy, col)
                if x0 == x1 and y0 == y1:
                    break
                e2 = 2 * err
                if e2 >= dy:
                    err += dy
                    x0 += sx
                if e2 <= dx:
                    err += dx
                    y0 += sy
    write_bytes(path, encode_png(w, h, fb))


def save_lines(out, w, h, segs, bg, op, lw, png=None):
    """按输出后缀写 SVG 或 PNG；png 参数可额外再出一张 PNG 预览。"""
    if Path(out).suffix.lower() == ".png":
        write_png_lines(out, w, h, segs, bg, op, lw)
        print("PNG  ->", out)
    else:
        write_svg(out, w, h, segs, bg, op, lw)
        print("SVG  ->", out)
    if png:
        write_png_lines(png, w, h, segs, bg, op, lw)
        print("PNG  ->", png)
