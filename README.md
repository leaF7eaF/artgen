# artgen 🎨

> Algorithms as paintbrushes — 把迭代、递推、递归画成海报。零依赖 CLI。

artgen 是一个纯 Python 标准库实现的生成艺术工具：给出算法和种子，输出 SVG / PNG。
没有第三方依赖，clone 下来就能跑。

## 快速开始

```bash
git clone https://github.com/leaF7eaF/artgen && cd artgen

# 方式一：直接当模块跑（零安装）
python3 -m artgen flow --seed 42 -o out.svg

# 方式二：安装成命令（可选，需要 setuptools）
pip install -e .
artgen flow --seed 42 -o out.svg   # 若不在 PATH，仍用 python3 -m artgen

# 看看有哪些生成器和调色板
python3 -m artgen list
```

## 生成器一览

| 命令 | 算法本体 | 输出 |
|------|----------|------|
| `flow` | 正弦叠加角度场 + 粒子欧拉积分 | 流线海报 SVG/PNG |
| `lsys` | 字符串重写（L-system）+ 海龟绘图 | 分形树 SVG/PNG |
| `julia` | 复迭代 `z → z² + c` 逃逸时间着色 | 朱利亚集 PNG |
| `attractor` | Clifford 吸引子 `x' = sin(ay) + c·cos(ax)` | 密度点图 PNG |
| `truchet` | 随机 Truchet 瓷砖 | 连续弧线迷宫 SVG/PNG |

### 常用参数

```bash
# 流场：换种子 / 换调色板 / 换画布
python3 -m artgen flow --seed 7 --palette ocean -o ocean.svg

# L-system：自定义重写规则
python3 -m artgen lsys --rule "X=F+[[X]-X]-F[-FX]+X" --rule "F=FF" \
  --gen 5 --angle 22.5 -o tree.svg --png tree.png

# Julia 集：换 c 换形状
python3 -m artgen julia --c-re -0.8 --c-im 0.156 --size 800 --iters 120 \
  --palette sunset -o julia.png

# Clifford 吸引子：换参数换形状
python3 -m artgen attractor --a -1.4 --b 1.6 --c 1.0 --d 0.7 \
  --size 800 --points 800000 -o attractor.png

# Truchet 瓷砖
python3 -m artgen truchet --grid 10 --seed 7 --palette ink -o truchet.svg
```

## 预览

| | |
|---|---|
| ![flow](examples/flow-42.png) | ![lsys](examples/lsys-tree.png) |
| ![julia](examples/julia-ink.png) | ![attractor](examples/attractor-ocean.png) |
| ![truchet](examples/truchet-ink.png) | |

示例均由 `examples/` 中的命令参数生成，直接复现即可。

## 原理（一页版）

- **flow**：把画布看成向量场，每个点 `(x,y)` 的方向 = 三个不同频率正弦的和。
  撒 N 个粒子，每个按 `p += dir(p)·Δ` 迭代几百步（欧拉法积分），轨迹连起来就是流线。
- **lsys**：一条字符串按规则自我复制（`X → F+[[X]-X]-F[-FX]+X`），迭代若干代后
  把字符当指令：`F` 前进画线、`+/-` 转向、`[`/`]` 递归进出，经典分形就出来了。
- **julia**：对画布上每个像素作为初始值 `z₀`，反复迭代 `z ← z² + c`；超过逃逸半径
  的像素按逃逸步数（带平滑修正）映射到调色板渐变。
- **attractor**：反复迭代 Clifford 映射 `x' = sin(a·y) + c·cos(a·x)`、
  `y' = sin(b·x) + d·cos(b·y)`，把落点累加到像素密度，密度越高颜色越亮。
- **truchet**：把画布切成网格，每格随机二选一：两条四分之一圆弧连接对角的边中点，
  相邻格自然连成连续的曲线迷宫。

每个生成器的参数都是"可调的数学"：种子、频率、角度、代数、吸引子参数——
换个数字就是一幅新画。

## 调色板

`ink`、`ocean`、`forest`、`ember`、`sunset`、`candy`、`mono`

## 项目结构

```
artgen/
├── artgen/
│   ├── cli.py              # 命令行入口
│   ├── palettes.py         # 调色板与颜色插值
│   ├── render.py           # SVG / PNG 渲染（纯标准库）
│   └── generators/         # 每个生成器一个模块
│       ├── flow.py
│       ├── lsys.py
│       ├── julia.py
│       ├── attractor.py
│       └── truchet.py
├── tests/test_artgen.py    # unittest 单测
├── examples/               # 示例图
├── .github/workflows/ci.yml
├── pyproject.toml
└── README.md
```

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- [x] flow / lsys / julia / attractor / truchet 五个生成器
- [ ] reaction-diffusion（豹纹 / 指纹）
- [ ] 动画导出（GIF）
- [ ] 画廊页 + GitHub Pages

## 作为 AI Skill 使用

`skills/artgen/SKILL.md` 是一份 Agent Skill 说明：AI 读到后会知道什么时候调用 artgen、怎么选生成器和参数。
装进支持 `SKILL.md` 的技能目录即可，比如：

```bash
cp -r skills/artgen ~/.claude/skills/artgen
```

之后对 AI 说「用算法给我画一张流场海报」，它就会调用 artgen 出图。

## 贡献

欢迎提 issue 或 PR 加新生成器：在 `artgen/generators/` 里新建模块，实现
`generate*` 与 `add_parser`，然后在 `generators/__init__.py` 注册即可。

## License

MIT
