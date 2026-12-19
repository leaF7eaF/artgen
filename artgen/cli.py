"""命令行入口。"""
import argparse

from . import generators
from .palettes import PALETTES


def _cmd_list(args):
    print("生成器：")
    for mod in generators.MODULES:
        print("  %-10s %s" % (mod.NAME, mod.DESC))
    print()
    print("调色板：")
    print("  " + ", ".join(sorted(PALETTES)))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="artgen",
        description="算法当画笔：把迭代、递推、递归画成 SVG/PNG 海报。",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    lp = sub.add_parser("list", help="列出所有生成器与调色板")
    lp.set_defaults(func=_cmd_list)

    for mod in generators.MODULES:
        mod.add_parser(sub)

    args = p.parse_args(argv)
    args.func(args)
    return 0
