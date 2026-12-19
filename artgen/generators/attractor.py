"""Clifford 吸引子：sin/cos 迭代 + 密度上色。"""
import math
import random

from ..palettes import PALETTES, gradient, hex2rgb
from ..render import write_png_rgb

NAME = "attractor"
DESC = "Clifford 吸引子：密度上色"


def generate_pixels(width, height, a=-1.4, b=1.6, c=1.0, d=0.7, points=600000,
                    palette="ocean", bg="#0b0b12", seed=0, scale=2.4):
    dens = [0] * (width * height)
    rng = random.Random(seed)
    x = rng.uniform(-0.1, 0.1)
    y = rng.uniform(-0.1, 0.1)
    sin, cos = math.sin, math.cos
    kx = width / (2.0 * scale)
    ky = height / (2.0 * scale)
    ox = width / 2.0
    oy = height / 2.0
    for _ in range(points):
        nx = sin(a * y) + c * cos(a * x)
        ny = sin(b * x) + d * cos(b * y)
        x, y = nx, ny
        px = int(x * kx + ox)
        py = int(y * ky + oy)
        if 0 <= px < width and 0 <= py < height:
            dens[py * width + px] += 1

    cols = gradient(palette, 1024)
    bgc = bytes(hex2rgb(bg))
    buf = bytearray(bgc * (width * height))
    maxd = max(dens)
    if maxd <= 0:
        return bytes(buf)
    log_max = math.log1p(maxd)
    for i, n in enumerate(dens):
        if n:
            idx = int(math.log1p(n) / log_max * 1023)
            if idx > 1023:
                idx = 1023
            pos = i * 3
            buf[pos:pos + 3] = cols[idx]
    return bytes(buf)


def add_parser(sub):
    p = sub.add_parser(NAME, help=DESC)
    p.add_argument("--a", type=float, default=-1.4)
    p.add_argument("--b", type=float, default=1.6)
    p.add_argument("--c", type=float, default=1.0)
    p.add_argument("--d", type=float, default=0.7)
    p.add_argument("--points", type=int, default=600000)
    p.add_argument("--size", type=int, default=800)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--scale", type=float, default=2.4)
    p.add_argument("--palette", default="ocean", choices=sorted(PALETTES))
    p.add_argument("--bg", default="#0b0b12")
    p.add_argument("-o", required=True, help="输出 PNG 文件")
    p.set_defaults(func=run)
    return p


def run(args):
    buf = generate_pixels(args.size, args.size, args.a, args.b, args.c, args.d,
                          args.points, args.palette, args.bg, args.seed, args.scale)
    write_png_rgb(args.o, args.size, args.size, buf)
    print("PNG  ->", args.o)
