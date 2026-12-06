# Builds _thumb.html, a 1600x900 thumbnail for the credit policy post: the matrix as a 5x5-pixel picture vs the full-resolution score.
# Both plots are real, saved by _thumb_plots.R (_matrix-dark.png, _strategic-dark.png).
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

text(W / 2, 95, "Low-resolution model", "title", HEAD, "middle")
text(W / 2, 142, "a credit policy matrix, drawn at full resolution", "sub", MUTED, "middle")

def panel(px, label, accent, img_file):
    PY, PW, PH = 190, 690, 540
    rect(px + 10, PY + 10, PW, PH, "#000", 'opacity=".55"')
    rect(px - 4, PY - 4, PW + 8, PH + 8, accent)
    rect(px, PY, PW, PH, PANEL)
    rect(px, PY, PW, 50, BAR)
    for i, c in enumerate([PINK, AMBER, MINT]):
        rect(px + 20 + i * 24, PY + 19, 12, 12, c)
    text(px + 104, PY + 33, label, "lbl", MUTED)
    img = base64.b64encode(pathlib.Path(__file__).with_name(img_file).read_bytes()).decode()
    iw = 630; ih = iw * 690 / 960
    out.append(f'<image x="{px + (PW - iw) / 2}" y="{PY + 50 + (PH - 50 - ih) / 2}" width="{iw}" height="{ih}" '
               f'href="data:image/png;base64,{img}"/>')


panel(95, "policy matrix: 5 x 5 pixels", PINK, "_matrix-dark.png")
panel(815, "strategic score: full resolution", MINT, "_strategic-dark.png")
text(95 + 345, 795, "mean test AUC 0.734", "verdict", PINK, "middle")
text(815 + 345, 795, "mean test AUC 0.744", "verdict", MINT, "middle")
text(W / 2, 860, "30,000 card clients · same two features: score + credit limit", "leg", MUTED, "middle")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:60px Silkscreen,monospace}} .sub{{font:500 28px 'IBM Plex Mono',monospace}}
.lbl{{font:600 20px 'IBM Plex Mono',monospace}} .leg{{font:600 24px 'IBM Plex Mono',monospace}} .verdict{{font:600 24px 'IBM Plex Mono',monospace}} .mark{{font:72px Silkscreen,monospace}}</style>
</head><body>{svg}</body></html>"""
pathlib.Path(__file__).with_name("_thumb.html").write_text(page, encoding="utf-8")
