# -*- coding: utf-8 -*-
"""SVG 绘图小工具：给报告插图共用。"""
import os, html

FONT = "'Microsoft YaHei','SimHei',sans-serif"
SERIF = "'SimSun',serif"


def esc(s):
    return html.escape(str(s), quote=True)


def head(w, h):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>
<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10 z" fill="#9aa5b1"/></marker>
</defs>
<rect width="100%" height="100%" fill="#ffffff"/>
'''


def box(x, y, w, h, text, fs=14, fill="#f5f6f8", stroke="#333", rx=5, bold=False, color="#1a1a1a", lh=None):
    lines = str(text).split("\n")
    fw = "bold" if bold else "normal"
    cy = y + h / 2
    lh = lh or fs + 6
    start = cy - (len(lines) - 1) * lh / 2 + fs * 0.36
    t = ""
    for i, ln in enumerate(lines):
        t += (f'<text x="{x + w / 2:.1f}" y="{start + i * lh:.1f}" font-family="{FONT}" font-size="{fs}" '
              f'font-weight="{fw}" fill="{color}" text-anchor="middle">{esc(ln)}</text>')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" ry="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.4"/>{t}')


def rbox(x, y, w, h, text, fs=14, fill="#eef3f9"):
    return box(x, y, w, h, text, fs=fs, fill=fill, rx=h / 2)


def diamond(cx, cy, w, h, text, fs=13, fill="#fff6e6"):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    lines = str(text).split("\n")
    lh = fs + 5
    start = cy - (len(lines) - 1) * lh / 2 + fs * 0.36
    t = ""
    for i, ln in enumerate(lines):
        t += f'<text x="{cx}" y="{start + i * lh:.1f}" font-family="{FONT}" font-size="{fs}" fill="#1a1a1a" text-anchor="middle">{esc(ln)}</text>'
    return f'<polygon points="{pts}" fill="{fill}" stroke="#333" stroke-width="1.4"/>{t}'


def line(pts, arrow=True, dash=None, color="#333", w=1.4, marker="a"):
    d = " ".join(f"{p[0]},{p[1]}" for p in pts)
    m = f' marker-end="url(#{marker})"' if arrow else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{w}"{da}{m}/>'


def label(x, y, text, fs=12, anchor="middle", color="#333", bg=True):
    w = len(text) * fs * 0.6
    r = ""
    if bg:
        dx = {"middle": w / 2, "start": -4, "end": w + 4}[anchor]
        r = f'<rect x="{x - dx:.1f}" y="{y - fs}" width="{w + 8:.1f}" height="{fs + 6}" fill="#fff" opacity="0.95"/>'
    return r + f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{fs}" fill="{color}" text-anchor="{anchor}">{esc(text)}</text>'


def save(outdir, name, body, w, h):
    p = os.path.join(outdir, name + ".html")
    with open(p, "w", encoding="utf-8") as f:
        f.write('<html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:#fff;}</style></head><body>')
        f.write(head(w, h) + body + "</svg></body></html>")
    print("wrote", p, w, h)
