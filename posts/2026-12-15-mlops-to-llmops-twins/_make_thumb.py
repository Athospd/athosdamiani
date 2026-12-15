# Builds _thumb.html, the 1600x900 thumbnail of the "MLOps to LLMOps, part 0" post: five rows of the twin table.
# Regenerate:
#   1. python _make_thumb.py
#   2. chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#        --screenshot=<absolute path>/thumbnail.png file:///<absolute path>/_thumb.html
#      (absolute paths: with relative ones Chrome reads _thumb.html as a host name)
import html, pathlib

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


def box(x, y, w, h, accent, s):
    rect(x - 3, y - 3, w + 6, h + 6, accent)
    rect(x, y, w, h, BAR)
    text(x + w // 2, y + h // 2 + 11, s, "row", HEAD, "middle")


rect(0, 0, W, H, BG)
out.append('<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>')
rect(0, 0, W, H, "url(#d)")
text(W // 2, 96, "mlops -> llmops", "title", HEAD, "middle")
text(W // 2, 146, "every mlops idea has a twin", "sub", MUTED, "middle")

panel(120, 190, 1360, 650, "part 0 · the twins", AMBER)
text(470, 290, "MLOPS", "col", SKY, "middle")
text(1130, 290, "LLMOPS", "col", MINT, "middle")
rows = [("feature table", "vector index"), ("AUC on a holdout", "an eval set you design"),
        ("champion vs challenger gate", "eval gate in CI"), ("endpoint p99", "time to first token"),
        ("compute cost", "tokens and GPU hours")]
for i, (a, b) in enumerate(rows):
    y = 320 + i * 100
    box(200, y, 540, 64, SKY, a)
    rect(764, y + 30, 70, 4, MUTED)
    out.append(f'<polygon points="830,{y + 20} 850,{y + 32} 830,{y + 44}" fill="{MUTED}"/>')
    box(860, y, 540, 64, MINT, b)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:64px Silkscreen,monospace}} .sub{{font:500 28px 'IBM Plex Mono',monospace}}
.lbl{{font:600 24px 'IBM Plex Mono',monospace}} .col{{font:28px Silkscreen,monospace}}
.row{{font:600 30px 'IBM Plex Mono',monospace}}</style>
</head><body>{svg}</body></html>"""
(here / "_thumb.html").write_text(page, encoding="utf-8")
