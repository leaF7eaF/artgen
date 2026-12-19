"""L-system：字符串重写 + 海龟绘图。"""
import math

from ..render import save_lines

NAME = "lsys"
DESC = "L-system：字符串重写长成分形"


def fit(segs, w, h, margin):
    if not segs:
        return []
    xs = [p[0] for pts, _ in segs for p in pts]
    ys = [p[1] for pts, _ in segs for p in pts]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    scale = min(
        (w - 2 * margin) / max(x1 - x0, 1e-6),
        (h - 2 * margin) / max(y1 - y0, 1e-6),
    )
    ox = (w - (x1 - x0) * scale) / 2 - x0 * scale
    oy = (h - (y1 - y0) * scale) / 2 - y0 * scale
    return [([(px * scale + ox, py * scale + oy) for px, py in pts], c) for pts, c in segs]


def generate(axiom="X", rules=None, angle=22.5, gen=5, color="#2f3e46", size=1000, margin=60):
    rules = rules or {}
    s = axiom
    for _ in range(gen):
        s = "".join(rules.get(ch, ch) for ch in s)
    a = math.radians(angle)
    x = y = 0.0
    heading = -math.pi / 2  # 初始朝上
    stack = []
    segs, cur = [], []
    for ch in s:
        if ch == "F":
            px, py = x, y
            x += math.cos(heading)
            y += math.sin(heading)
            if not cur:
                cur = [(px, py)]
            cur.append((x, y))
        elif ch == "+":
            heading += a
        elif ch == "-":
            heading -= a
        elif ch == "[":
            if len(cur) > 1:
                segs.append((cur, color))
            stack.append((x, y, heading))
            cur = [(x, y)]
        elif ch == "]":
            if len(cur) > 1:
                segs.append((cur, color))
            x, y, heading = stack.pop()
            cur = [(x, y)]
    if len(cur) > 1:
        segs.append((cur, color))
    return fit(segs, size, size, margin)


def add_parser(sub):
    p = sub.add_parser(NAME, help=DESC)
    p.add_argument("--axiom", default="X")
    p.add_argument("--rule", action="append", default=[],
                   help="重写规则，可多次：--rule \"X=F+[[X]-X]-F[-FX]+X\"")
    p.add_argument("--angle", type=float, default=22.5)
    p.add_argument("--gen", type=int, default=5)
    p.add_argument("--size", type=int, default=1000)
    p.add_argument("--color", default="#2f3e46")
    p.add_argument("--bg", default="#f7f2e9")
    p.add_argument("-o", required=True, help="输出文件（.svg 或 .png）")
    p.add_argument("--png", help="同时输出 PNG 预览")
    p.set_defaults(func=run)
    return p


def run(args):
    rules = dict(r.split("=", 1) for r in args.rule)
    segs = generate(args.axiom, rules, args.angle, args.gen, args.color, args.size)
    save_lines(args.o, args.size, args.size, segs, args.bg, 0.9, 1.1, args.png)
