# Builds _thumb.html, the 1600x900 thumbnail for the survival trees post: the classifier returns a label,
# the survival tree returns a time curve. The curve is real R output, _curve.png, made with _curve.R
# (Kaplan-Meier on the 6,000 simulated loans). Render to PNG with headless Chrome:
#   chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#     --screenshot=thumbnail.png _thumb.html
import base64, html, pathlib

W, H = 1600, 900
BG, PANEL, BAR = "#0b0d10", "#12161b", "#10141a"
TEXT, HEAD, MUTED = "#cfd5dc", "#eef1f4", "#7c8692"
MINT, AMBER, PINK, SKY, LILAC = "#6ee7a0", "#f2b84b", "#ff7eb6", "#6cc4ff", "#b69cff"
out = []


def rect(x, y, w, h, c, extra=""):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')


def text(x, y, s, cls, fill=TEXT, anchor="start"):
    out.append(f'<text x="{x}" y="{y}" class="{cls}" fill="{fill}" text-anchor="{anchor}">{html.escape(s)}</text>')


rect(0, 0, W, H, BG)
out.append('<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>')
rect(0, 0, W, H, "url(#d)")


def panel(x, y, w, h, label, accent):
    rect(x + 10, y + 10, w, h, "#000", 'opacity=".55"')
    rect(x - 4, y - 4, w + 8, h + 8, accent)
    rect(x, y, w, h, PANEL)
    rect(x, y, w, 50, BAR)
    for i, c in enumerate([PINK, AMBER, MINT]):
        rect(x + 20 + i * 24, y + 19, 12, 12, c)
    text(x + 104, y + 34, label, "lbl", accent)


def button(cx, y, w, label, accent):
    rect(cx - w // 2 - 4, y - 4, w + 8, 96, accent)
    rect(cx - w // 2, y, w, 88, PANEL)
    text(cx, y + 60, label, "btn", accent, "middle")


text(W // 2, 112, "a label vs a time", "title", HEAD, "middle")

# left: the classifier -> a label
LX, LY, LW, LH = 80, 190, 560, 600
panel(LX, LY, LW, LH, "the classifier", SKY)
cx = LX + LW // 2
text(cx, LY + 165, "default within", "q", TEXT, "middle")
text(cx, LY + 210, "6 months?", "q", TEXT, "middle")
button(cx - 120, LY + 290, 190, "YES", PINK)
button(cx + 120, LY + 290, 190, "NO", MINT)
text(cx, LY + 520, "one label", "out", SKY, "middle")

# "vs" between the panels
text(700, LY + LH // 2 + 18, "vs", "vs", MUTED, "middle")

# right: the survival tree -> a time curve
RX, RY, RW, RH = 760, 190, 760, 600
panel(RX, RY, RW, RH, "the survival tree", MINT)
text(RX + RW // 2, RY + 110, "when?", "q", TEXT, "middle")
img = base64.b64encode(pathlib.Path(__file__).with_name("_curve.png").read_bytes()).decode()
iw = RW - 60
ih = iw * 690 / 1140
out.append(f'<image x="{RX + 30}" y="{RY + 125}" width="{iw}" height="{ih}" href="data:image/png;base64,{img}"/>')
text(RX + RW // 2, RY + 578, "a curve over time", "out", MINT, "middle")
text(RX + RW, RY + RH + 50, "simulated portfolio · 6,000 loans", "tag", AMBER, "end")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:64px Silkscreen,monospace}} .vs{{font:36px Silkscreen,monospace}}
.lbl{{font:600 24px 'IBM Plex Mono',monospace}} .q{{font:500 36px 'IBM Plex Mono',monospace}}
.btn{{font:44px Silkscreen,monospace}} .out{{font:600 32px 'IBM Plex Mono',monospace}}
.tag{{font:18px Silkscreen,monospace}}</style>
</head><body>{svg}</body></html>"""
pathlib.Path(__file__).with_name("_thumb.html").write_text(page, encoding="utf-8")
