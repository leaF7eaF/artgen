"""Julia 集：z -> z^2 + c 的逃逸时间着色。"""
import math

from ..palettes import PALETTES, gradient, hex2rgb
from ..render import write_png_rgb

NAME = "julia"
DESC = "Julia 集：迭代逃逸时间上色"
DEFAULT_C = (-0.7269, 0.1889)


def generate_pixels(width, height, cre, cim, iters, palette, bg, scale=1.5):
    cols = gradient(palette, 1024)
    bgc = bytes(hex2rgb(bg))
    buf = bytearray(width * height * 3)
    kx = scale / (width / 2.0)
    ky = scale / (height / 2.0)
    hw, hh = width / 2.0, height / 2.0
    ln2 = math.log(2.0)
    pos = 0
    for py in range(height):
        ci = (py - hh) * ky
        for px in range(width):
            cr = (px - hw) * kx
            zr, zi = cr, ci
            n = 0
            while n < iters:
                zr2 = zr * zr
                zi2 = zi * zi
                if zr2 + zi2 > 4.0:
                    break
                zi = 2.0 * zr * zi + cim
                zr = zr2 - zi2 + cre
                n += 1
            if n >= iters:
                buf[pos:pos + 3] = bgc
            else:
                ratio = zr * zr + zi * zi
                if ratio <= 1.0001:
                    ratio = 1.0001
                mu = n + 1.0 - math.log(0.5 * math.log(ratio)) / ln2
                t = mu / iters
                if t < 0.0:
                    t = 0.0
                elif t > 1.0:
                    t = 1.0
                buf[pos:pos + 3] = cols[int(t * 1023)]
            pos += 3
    return bytes(buf)


def add_parser(sub):
    p = sub.add_parser(NAME, help=DESC)
    p.add_argument("--c-re", type=float, default=DEFAULT_C[0])
    p.add_argument("--c-im", type=float, default=DEFAULT_C[1])
    p.add_argument("--size", type=int, default=700)
    p.add_argument("--iters", type=int, default=100)
    p.add_argument("--scale", type=float, default=1.5)
    p.add_argument("--palette", default="ink", choices=sorted(PALETTES))
    p.add_argument("--bg", default="#0b0b12")
    p.add_argument("-o", required=True, help="输出 PNG 文件")
    p.set_defaults(func=run)
    return p


def run(args):
    buf = generate_pixels(args.size, args.size, args.c_re, args.c_im, args.iters,
                          args.palette, args.bg, args.scale)
    write_png_rgb(args.o, args.size, args.size, buf)
    print("PNG  ->", args.o)
