"""生成器注册表。"""
from . import attractor, flow, julia, lsys, truchet

MODULES = (flow, lsys, julia, attractor, truchet)
