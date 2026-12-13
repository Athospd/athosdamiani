# Builds _thumb.html, the 1600x900 thumbnail for the square-vs-rectangular-kernel post: the two toy spectrograms
# (bird line in band 3, frog line in band 6) under each kernel, with the predicted P(bird) read from the post's
# frozen render (_freeze/.../execute-results/html.json), so render the post first. Then screenshot with headless Chrome:
#   chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#     --screenshot=thumbnail.png _thumb.html
import html, json, pathlib, re

W, H = 1600, 900
BG, PANEL, BAR = "#0b0d10", "#12161b", "#10141a"
TEXT, HEAD, MUTED = "#cfd5dc", "#eef1f4", "#7c8692"
MINT, AMBER, PINK, SKY, LILAC = "#6ee7a0", "#f2b84b", "#ff7eb6", "#6cc4ff", "#b69cff"
here = pathlib.Path(__file__).parent
frozen = json.loads((here.parents[1] / "_freeze/posts" / here.name / "index/execute-results/html.json")
                    .read_text(encoding="utf-8"))["result"]["markdown"]
sq = re.search(r"The square kernel says ([0-9.]+) for both", frozen).group(1)
rb, rf = re.search(r"gives the bird ([0-9.]+) and the frog ([0-9.]+)", frozen).groups()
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


C = 32  # cell size


def spectrogram(x, y, line_row, name, kernel, accent):
    """8 bands x 6 time steps: 0.9 everywhere, 0 on line_row for the first 3 steps (rows/cols 1-based)."""
    text(x + 3 * C, y - 16, name, "lbl", HEAD, "middle")
    for r in range(1, 9):
        for c in range(1, 7):
            rect(x + (c - 1) * C + 2, y + (r - 1) * C + 2, C - 4, C - 4, BG if (r == line_row and c <= 3) else TEXT)
    r0, c0, nr, nc = kernel
    out.append(f'<rect x="{x + (c0 - 1) * C - 3}" y="{y + (r0 - 1) * C - 3}" width="{nc * C + 6}" height="{nr * C + 6}" '
               f'fill="none" stroke="{accent}" stroke-width="5"/>')


rect(0, 0, W, H, BG)
out.append('<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>')
rect(0, 0, W, H, "url(#d)")

text(W // 2, 104, "square vs rectangular", "title", HEAD, "middle")
text(W // 2, 158, "a bird and a frog in two toy spectrograms  ·  one conv layer in {torch}", "sub", MUTED, "middle")

PY, PW, PH = 220, 680, 570
for px, label, accent, kern_b, kern_f, nums, verdict in (
        (80, "kernel 3×3", AMBER, (2, 1, 3, 3), (5, 1, 3, 3), f"P(bird): {sq} and {sq}", "can't tell them apart"),
        (840, "kernel 8×1", LILAC, (1, 2, 8, 1), (1, 2, 8, 1), f"P(bird): {rb} and {rf}", "hears the pitch")):
    panel(px, PY, PW, PH, label, accent)
    gx = px + (PW - (12 * C + 80)) // 2
    spectrogram(gx, PY + 120, 3, "bird", kern_b, accent)
    spectrogram(gx + 6 * C + 80, PY + 120, 6, "frog", kern_f, accent)
    text(px + PW // 2, PY + 445, nums, "num", TEXT, "middle")
    text(px + PW // 2, PY + 510, verdict, "out", accent, "middle")

text(W - 80, PY + PH + 55, "toy data", "tag", AMBER, "end")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:64px Silkscreen,monospace}} .sub{{font:500 26px 'IBM Plex Mono',monospace}}
.lbl{{font:600 24px 'IBM Plex Mono',monospace}} .num{{font:500 26px 'IBM Plex Mono',monospace}}
.out{{font:600 34px 'IBM Plex Mono',monospace}} .tag{{font:18px Silkscreen,monospace}}</style>
</head><body>{svg}</body></html>"""
(here / "_thumb.html").write_text(page, encoding="utf-8")
print(sq, rb, rf)
