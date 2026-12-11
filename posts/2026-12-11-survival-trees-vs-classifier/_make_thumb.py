# Builds _thumb.html, the 1600x900 thumbnail for the survival trees post.
# The curve is real R output, _stretch.png, made with _stretch.R (Kaplan-Meier on 6 / 60 / 600 / 6,000 simulated loans).
# Render to PNG with headless Chrome:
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
    text(x + 104, y + 33, label, "lbl", MUTED)


# left: the real Kaplan-Meier curves
PX, PY, PW, PH = 80, 90, 940, 640
panel(PX, PY, PW, PH, "survfit(Surv(time, event) ~ 1)", MINT)
img = base64.b64encode(pathlib.Path(__file__).with_name("_stretch.png").read_bytes()).decode()
iw = PW - 40
ih = iw * 810 / 1380
out.append(f'<image x="{PX + 20}" y="{PY + 50 + (PH - 50 - ih) / 2}" width="{iw}" height="{ih}" '
           f'href="data:image/png;base64,{img}"/>')
text(PX + PW, PY + PH + 52, "simulated portfolio", "tag", AMBER, "end")

# right: title and the legend of sample sizes
TX = 1290
text(TX, 205, "survival", "title", HEAD, "middle")
text(TX, 275, "trees", "title", HEAD, "middle")
text(TX, 340, "vs the classifier", "sub", MUTED, "middle")
text(TX, 380, "a curve, not a yes or no", "sub", MUTED, "middle")
for i, (n, c) in enumerate([("6 loans", "#3d6f8c"), ("60 loans", "#5a8fb0"), ("600 loans", SKY), ("6,000 loans", MINT)]):
    y = 480 + i * 52
    rect(TX - 150, y - 10, 44, 6, c)
    text(TX - 90, y, n, "leg", TEXT)
y = 480 + 4 * 52
for k in range(4):
    rect(TX - 150 + k * 12, y - 10, 6, 6, TEXT)
text(TX - 90, y, "true curve", "leg", TEXT)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:68px Silkscreen,monospace}} .sub{{font:500 27px 'IBM Plex Mono',monospace}}
.lbl{{font:600 20px 'IBM Plex Mono',monospace}} .leg{{font:600 24px 'IBM Plex Mono',monospace}}
.tag{{font:18px Silkscreen,monospace}}</style>
</head><body>{svg}</body></html>"""
pathlib.Path(__file__).with_name("_thumb.html").write_text(page, encoding="utf-8")
