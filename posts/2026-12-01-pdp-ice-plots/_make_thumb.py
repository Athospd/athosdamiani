# Builds _thumb.html, a 1600x900 thumbnail for the PDP/ICE post: SHAP dependence vs ICE curves of x1.
# Both plots are real, saved by the last chunk of index.qmd (_shap-dark.png, _ice-dark.png).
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

text(W / 2, 95, "SHAP vs ICE", "title", HEAD, "middle")
text(W / 2, 142, "how does the model use x1?", "sub", MUTED, "middle")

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


# left: SHAP dependence (misleading for type 1); right: ICE curves (the simulated truth)
panel(95, "SHAP dependence of x1", PINK, "_shap-dark.png")
panel(815, "ICE curves of x1", MINT, "_ice-dark.png")
# marks in each panel's empty bottom-right corner: ??? for SHAP, a pixel check for ICE
text(95 + 690 - 30, 730 - 32, "???", "mark", PINK, "end")
check = ["........XX", ".......XX.", "XX....XX..", ".XX..XX...", "..XXXX....", "...XX....."]
P = 11
cx0, cy0 = 815 + 690 - 30 - 10 * P, 730 - 32 - 6 * P
for r, row in enumerate(check):
    for k, ch in enumerate(row):
        if ch == "X":
            rect(cx0 + k * P, cy0 + r * P, P, P, MINT)
text(95 + 345, 790, "type 1 rises, but x1 does nothing there", "verdict", PINK, "middle")
text(815 + 345, 790, "flat, parabola, line: the true shapes", "verdict", MINT, "middle")

# legend
for i, (c, name) in enumerate([(AMBER, "type 1"), (PINK, "type 2"), (SKY, "type 3")]):
    x = 560 + i * 200
    rect(x, 832, 26, 26, c)
    text(x + 40, 854, name, "leg", HEAD)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:60px Silkscreen,monospace}} .sub{{font:500 28px 'IBM Plex Mono',monospace}}
.lbl{{font:600 20px 'IBM Plex Mono',monospace}} .leg{{font:600 24px 'IBM Plex Mono',monospace}} .verdict{{font:600 24px 'IBM Plex Mono',monospace}} .mark{{font:72px Silkscreen,monospace}}</style>
</head><body>{svg}</body></html>"""
pathlib.Path(__file__).with_name("_thumb.html").write_text(page, encoding="utf-8")
