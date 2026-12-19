"""调色板与颜色插值。"""

PALETTES = {
    "ink":    ["#1d3557", "#3d5a80", "#457b9d", "#f4a261", "#e63946"],
    "ocean":  ["#03045e", "#0077b6", "#00b4d8", "#90e0ef", "#f77f00"],
    "forest": ["#1b4332", "#2d6a4f", "#74c69d", "#d4a373", "#f4f1de"],
    "ember":  ["#6f1d1b", "#9d0208", "#bb9457", "#e9c46a", "#432818"],
    "sunset": ["#0b132b", "#5b0e2d", "#e63946", "#ff9f1c", "#ffd166"],
    "candy":  ["#ff99c8", "#fcf6bd", "#d0f4de", "#a9def9", "#e4c1f9"],
    "mono":   ["#111111", "#444444", "#888888", "#bbbbbb", "#eeeeee"],
}


def hex2rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def gradient(name, n):
    """沿调色板线性插值出 n 个颜色，每个为 (r, g, b) 字节串。"""
    cols = [hex2rgb(c) for c in PALETTES[name]]
    k = len(cols)
    out = []
    for i in range(n):
        t = i / max(n - 1, 1) * (k - 1)
        j = min(int(t), k - 2)
        f = t - j
        a, b = cols[j], cols[j + 1]
        out.append(bytes(int(a[m] + (b[m] - a[m]) * f) for m in range(3)))
    return out
