# Builds _thumb.html, the 1600x900 thumbnail for the one-neuron post: the weights of 1,000 bootstrap fits
# split in two (b1 near -3 and +3) while their curves are one band. Both images are real R output from
# _thumb_plots.R (_weights.png, _curves.png). Render to PNG with headless Chrome:
#   chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#     --screenshot=thumbnail.png _thumb.html
import base64, html, pathlib

W, H = 1600, 900
BG, PANEL, BAR = "#0b0d10", "#12161b", "#10141a"
TEXT, HEAD, MUTED = "#cfd5dc", "#eef1f4", "#7c8692"
MINT, AMBER, PINK, SKY, LILAC = "#6ee7a0", "#f2b84b", "#ff7eb6", "#6cc4ff", "#b69cff"
here = pathlib.Path(__file__).parent
out = []


def rect(x, y, w, h, c, extra=""):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')


def text(x, y, s, cls, fill=TEXT, anchor="start"):
    out.append(f'<text x="{x}" y="{y}" class="{cls}" fill="{fill}" text-anchor="{anchor}">{html.escape(s)}</text>')


def panel(x, y, w, h, label, accent):
    rect(x + 10, y + 10, w, h, "#000", 'opacity=".55"')
    rect(x - 4, y - 4, w + 8, h + 8, accent)
    rect(x, y, w, h, PANEL)
    rect(x, y, w, 50, BAR)
    for i, c in enumerate([PINK, AMBER, MINT]):
        rect(x + 20 + i * 24, y + 19, 12, 12, c)
    text(x + 104, y + 34, label, "lbl", accent)


def image(name, x, y, w):
    b = base64.b64encode((here / name).read_bytes()).decode()
    out.append(f'<image x="{x}" y="{y}" width="{w}" height="{w * 540 / 960}" href="data:image/png;base64,{b}"/>')


rect(0, 0, W, H, BG)
out.append('<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>')
rect(0, 0, W, H, "url(#d)")

text(W // 2, 104, "one neuron, two answers", "title", HEAD, "middle")
text(W // 2, 158, "y = b0 + b1 · tanh(b2 + b3 · x)   ·   1,000 bootstrap fits", "sub", MUTED, "middle")

PY, PW, PH = 220, 680, 560
panel(80, PY, PW, PH, "the weights: b1", LILAC)
image("_weights.png", 80 + 20, PY + 90, PW - 40)
text(80 + PW // 2, PY + PH - 50, "two answers", "out", LILAC, "middle")

panel(840, PY, PW, PH, "the predictions", MINT)
image("_curves.png", 840 + 20, PY + 90, PW - 40)
text(840 + PW // 2, PY + PH - 50, "one answer", "out", MINT, "middle")

text(W - 80, PY + PH + 60, "simulated data · 500 points", "tag", AMBER, "end")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:64px Silkscreen,monospace}} .sub{{font:500 26px 'IBM Plex Mono',monospace}}
.lbl{{font:600 24px 'IBM Plex Mono',monospace}} .out{{font:600 34px 'IBM Plex Mono',monospace}}
.tag{{font:18px Silkscreen,monospace}}</style>
</head><body>{svg}</body></html>"""
(here / "_thumb.html").write_text(page, encoding="utf-8")
