"""Truchet 瓷砖：随机弧线拼出连续波纹。"""
import math
import random

from ..palettes import PALETTES
from ..render import save_lines

NAME = "truchet"
DESC = "Truchet 瓷砖：随机弧线迷宫"


def generate(grid=8, size=1000, seed=42, palette="ink", margin=0.0, steps=18):
    rng = random.Random(seed)
    colors = PALETTES[palette]
    s = (size - 2 * margin) / grid
    r = s / 2.0

    def arc(cx, cy, a0, a1):
        pts = []
        for k in range(steps + 1):
            t = a0 + (a1 - a0) * k / steps
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        return pts

    segs = []
    for j in range(grid):
        for i in range(grid):
            x0 = margin + i * s
            y0 = margin + j * s
            color = rng.choice(colors)
            if rng.random() < 0.5:
                # 弧心在左上角 / 右下角
                segs.append((arc(x0, y0, 0.0, math.pi / 2), color))
                segs.append((arc(x0 + s, y0 + s, math.pi, 1.5 * math.pi), color))
            else:
                # 弧心在右上角 / 左下角
                segs.append((arc(x0 + s, y0, math.pi / 2, math.pi), color))
                segs.append((arc(x0, y0 + s, 1.5 * math.pi, 2 * math.pi), color))
    return segs


def add_parser(sub):
    p = sub.add_parser(NAME, help=DESC)
    p.add_argument("--grid", type=int, default=8)
    p.add_argument("--size", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--palette", default="ink", choices=sorted(PALETTES))
    p.add_argument("--bg", default="#f7f2e9")
    p.add_argument("-o", required=True, help="输出文件（.svg 或 .png）")
    p.add_argument("--png", help="同时输出 PNG 预览")
    p.set_defaults(func=run)
    return p


def run(args):
    segs = generate(args.grid, args.size, args.seed, args.palette)
    lw = max(1.0, args.size / args.grid * 0.08)
    save_lines(args.o, args.size, args.size, segs, args.bg, 1.0, lw, args.png)
