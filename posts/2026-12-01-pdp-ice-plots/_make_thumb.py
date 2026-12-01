# Builds _thumb.html, a 1600x900 thumbnail for the PDP/ICE post.
# The curves are the post's real ICE plot, _ice-dark.png, saved by the last chunk of index.qmd.
# Render to PNG with headless Chrome:
#   chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#     --screenshot=thumbnail.png _thumb.html
import base64, html, pathlib

W, H = 1600, 900
BG, PANEL, BAR = "#0b0d10", "#12161b", "#10141a"
HEAD, MUTED = "#eef1f4", "#7c8692"
MINT, AMBER, PINK, SKY = "#6ee7a0", "#f2b84b", "#ff7eb6", "#6cc4ff"
out = []


def rect(x, y, w, h, c, extra=""):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')


def text(x, y, s, cls, fill=HEAD, anchor="start"):
    out.append(f'<text x="{x}" y="{y}" class="{cls}" fill="{fill}" text-anchor="{anchor}">{html.escape(s)}</text>')


rect(0, 0, W, H, BG)
out.append('<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>')
rect(0, 0, W, H, "url(#d)")

text(W / 2, 105, "PDP and ICE plots", "title", HEAD, "middle")
text(W / 2, 155, "how does the model use a feature?", "sub", MUTED, "middle")

# panel with the real ICE curves
PX, PY, PW, PH = 110, 210, 1080, 640
rect(PX + 10, PY + 10, PW, PH, "#000", 'opacity=".55"')
rect(PX - 4, PY - 4, PW + 8, PH + 8, MINT)
rect(PX, PY, PW, PH, PANEL)
rect(PX, PY, PW, 50, BAR)
for i, c in enumerate([PINK, AMBER, MINT]):
    rect(PX + 20 + i * 24, PY + 19, 12, 12, c)
text(PX + 104, PY + 33, "ICE curves of x1, coloured by type", "lbl", MUTED)
img = base64.b64encode(pathlib.Path(__file__).with_name("_ice-dark.png").read_bytes()).decode()
iw = 980; ih = iw * 780 / 1350
out.append(f'<image x="{PX + (PW - iw) / 2}" y="{PY + 50 + (PH - 50 - ih) / 2}" width="{iw}" height="{ih}" '
           f'href="data:image/png;base64,{img}"/>')

# legend: the three shapes the curves reveal
LX = 1250
for i, (c, name, shape) in enumerate([(AMBER, "type 1", "flat"), (PINK, "type 2", "parabola"), (SKY, "type 3", "line")]):
    y = 330 + i * 150
    rect(LX, y - 26, 34, 34, c)
    text(LX + 56, y, name, "leg", HEAD)
    text(LX + 56, y + 40, shape, "leg2", MUTED)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:60px Silkscreen,monospace}} .sub{{font:500 28px 'IBM Plex Mono',monospace}}
.lbl{{font:600 20px 'IBM Plex Mono',monospace}} .leg{{font:600 32px 'IBM Plex Mono',monospace}}
.leg2{{font:500 26px 'IBM Plex Mono',monospace}}</style>
</head><body>{svg}</body></html>"""
pathlib.Path(__file__).with_name("_thumb.html").write_text(page, encoding="utf-8")
