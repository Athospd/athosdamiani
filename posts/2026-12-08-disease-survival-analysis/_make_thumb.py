# Builds _thumb.html, a 1600x900 thumbnail for the disease survival post.
# The curve is the real Kaplan-Meier plot, km-by-treatment.png, made with _km.R.
# Render to PNG with headless Chrome:
#   chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#     --screenshot=thumbnail.png _thumb.html
import base64, html, pathlib

W, H = 1600, 900
BG, PANEL, BAR, BORDER = "#0b0d10", "#12161b", "#10141a", "#262c35"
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


# left: the real KM curve by treatment
PX, PY, PW, PH = 80, 60, 920, 580
panel(PX, PY, PW, PH, "tar_read(fit_tx)", MINT)
img = base64.b64encode(pathlib.Path(__file__).with_name("km-by-treatment.png").read_bytes()).decode()
iw, ih = PW - 60, (PW - 60) * 1000 / 1600
out.append(f'<image x="{PX + 30}" y="{PY + 50 + (PH - 50 - ih) / 2}" width="{iw}" height="{ih}" '
           f'href="data:image/png;base64,{img}"/>')

# right: title
TX = 1245
text(TX, 235, "disease", "title", HEAD, "middle")
text(TX, 305, "survival analysis", "sub", MUTED, "middle")
text(TX, 345, "as a {targets} pipeline", "sub", MUTED, "middle")
# pixel arrow down
c = 8
for i in range(7):
    rect(TX - c, 395 + i * c, 2 * c, c, MUTED)
for k, cols in enumerate([range(-4, 4), range(-3, 3), range(-2, 2), range(-1, 1)]):
    for r in cols:
        rect(TX + r * c, 451 + k * c, c, c, MUTED)
text(TX, 545, "192 children", "stat", MINT, "middle")
text(TX, 590, "median recovery", "stat2", TEXT, "middle")
text(TX, 630, "68 vs 131 days", "stat2", TEXT, "middle")

# bottom: the pipeline chain
GX, GY, GW, GH = 80, 690, 1440, 140
panel(GX, GY, GW, GH, "_targets.R", SKY)
chain = "raw -> d -> fit_tx / uni -> cox_full -> zph -> report_inference"
text(GX + GW // 2, GY + 98, chain, "chain", TEXT, "middle")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:64px Silkscreen,monospace}} .sub{{font:500 25px 'IBM Plex Mono',monospace}}
.lbl{{font:600 20px 'IBM Plex Mono',monospace}} .chain{{font:600 26px 'IBM Plex Mono',monospace}}
.stat{{font:600 26px 'IBM Plex Mono',monospace}} .stat2{{font:500 24px 'IBM Plex Mono',monospace}}</style>
</head><body>{svg}</body></html>"""
pathlib.Path(__file__).with_name("_thumb.html").write_text(page, encoding="utf-8")
