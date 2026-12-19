"""流场：正弦叠加角度场，粒子顺流积分成线。"""
import math
import random

from ..palettes import PALETTES
from ..render import save_lines

NAME = "flow"
DESC = "流场：粒子顺流成线"


def generate(width=1080, height=1350, count=900, steps=320, seed=42, palette="ink"):
    rng = random.Random(seed)
    colors = PALETTES[palette]
    weights = [1.0 + (len(colors) - i - 1) * 0.8 for i in range(len(colors))]
    sc = 0.0035
    m = min(width, height) * 0.03

    def angle(x, y):
        return (
            math.sin(x * sc * 1.9 + seed * 0.37)
            + math.cos(y * sc * 2.3 - seed * 0.61)
            + math.sin((x + y) * sc * 1.1 + seed * 0.17)
        ) * 2.1

    segs = []
    for _ in range(count):
        x = rng.uniform(m, width - m)
        y = rng.uniform(m, height - m)
        color = rng.choices(colors, weights=weights)[0]
        pts = [(x, y)]
        for _ in range(steps):
            a = angle(x, y)
            x += math.cos(a) * 2.0
            y += math.sin(a) * 2.0
            if not (m * 0.3 <= x <= width - m * 0.3 and m * 0.3 <= y <= height - m * 0.3):
                break
            pts.append((x, y))
        if len(pts) > 6:
            segs.append((pts, color))
    return segs


def add_parser(sub):
    p = sub.add_parser(NAME, help=DESC)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--count", type=int, default=900)
    p.add_argument("--steps", type=int, default=320)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1350)
    p.add_argument("--palette", default="ink", choices=sorted(PALETTES))
    p.add_argument("--bg", default="#f7f2e9")
    p.add_argument("-o", required=True, help="输出文件（.svg 或 .png）")
    p.add_argument("--png", help="同时输出 PNG 预览")
    p.set_defaults(func=run)
    return p


def run(args):
    segs = generate(args.width, args.height, args.count, args.steps, args.seed, args.palette)
    save_lines(args.o, args.width, args.height, segs, args.bg, 0.5, 1.2, args.png)
