---
name: artgen
description: 用算法生成海报 / 分形 / 像素艺术图：流场（flow）、L-system 分形树（lsys）、Julia 集（julia）、Clifford 吸引子（attractor）、Truchet 瓷砖（truchet），输出 SVG 或 PNG。用户说「用算法画一张图」「生成海报 / 分形 / 流场图」「跑一下 artgen」时使用。不用于普通数据可视化图表。
whenToUse: 用户想要由算法生成的图像（流线、分形、混沌吸引子、几何纹样），或者明确点名 artgen / 这些生成器；需要换种子、颜色、参数反复出图时。
---

# artgen — 算法当画笔

artgen 是零依赖 Python CLI，5 个生成器，输出 SVG / PNG。
在 artgen 仓库根目录执行 `python3 -m artgen`（`pip install -e .` 之后也可以直接用 `artgen`）。

## 流程

1. 确认环境：`python3 -m artgen list` 能列出 5 个生成器和 7 个调色板；失败说明当前目录或 Python 环境不对。
2. 按用户意图选生成器（见下表）。
3. 参数不确定时，先用默认参数小尺寸出一张 PNG 预览，再按用户反馈调整。
4. 输出路径用用户指定的；没指定就写 `out/<生成器>-<种子>.<ext>`。
5. 回复里给出生成的文件路径和所用命令。

## 生成器速查

| 意图 | 命令 | 关键参数 |
|---|---|---|
| 流线、羽毛、风、海报 | `flow` | `--seed --count --steps --width --height --palette --bg` |
| 树、分形、递归、规则重写 | `lsys` | `--rule "X=..." --rule "F=FF" --gen --angle --color --size` |
| 自相似复分形、Julia 集 | `julia` | `--c-re --c-im --size --iters --scale --palette --bg` |
| 奇异吸引子、丝带、粒子点阵 | `attractor` | `--a --b --c --d --size --points --seed --palette --bg` |
| 几何、迷宫、弧线纹样、瓷砖 | `truchet` | `--grid --seed --size --palette --bg` |

调色板：`ink` `ocean` `forest` `ember` `sunset` `candy` `mono`

## 常用配方

```bash
# 海报（同时出 SVG 和 PNG 预览）
python3 -m artgen flow --seed 42 -o out/flow.svg --png out/flow.png

# 分形树
python3 -m artgen lsys --rule "X=F+[[X]-X]-F[-FX]+X" --rule "F=FF" \
  --gen 5 --angle 22.5 -o out/tree.svg --png out/tree.png

# Julia 集
python3 -m artgen julia --c-re -0.8 --c-im 0.156 --size 800 --iters 120 \
  --palette sunset -o out/julia.png

# Clifford 吸引子
python3 -m artgen attractor --size 800 --points 800000 \
  --palette ocean -o out/attractor.png

# Truchet 瓷砖
python3 -m artgen truchet --grid 8 --seed 7 -o out/truchet.svg --png out/truchet.png
```

## 注意

- `flow`、`lsys`、`truchet` 的 `-o` 可以是 `.svg` 或 `.png`；`julia`、`attractor` 只输出 PNG。
- 结果确定性可复现：同种子、同参数、同输出。
- 参数没把握就用默认值先小尺寸试跑；`--size 1600`、`--points 5000000` 这类大参数会明显变慢，先告知用户再跑。
- 用户想换风格时，优先动 `--palette` 和 `--seed`；想换形状再动算法参数（`--c-re/--c-im`、`--a/--b/--c/--d`、`--rule`）。
