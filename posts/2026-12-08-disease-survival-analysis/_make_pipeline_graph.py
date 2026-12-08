# Builds _pipeline-graph.html, the pipeline DAG redrawn in the blog's pixel theme
# (dark background, dot grid, sharp panels). Edges follow _targets.R and the
# tar_read() calls in the *_targets.qmd reports.
# Render to PNG with headless Chrome:
#   chrome --headless=new --hide-scrollbars --window-size=2000,780 --force-device-scale-factor=2 \
#     --screenshot=pipeline-graph.png _pipeline-graph.html
import html, pathlib

W, H = 2000, 780
BG, PANEL = "#0b0d10", "#12161b"
TEXT, HEAD, MUTED, EDGE = "#cfd5dc", "#eef1f4", "#7c8692", "#5b6672"
MINT, AMBER, SKY = "#6ee7a0", "#f2b84b", "#6cc4ff"
NW, NH = 270, 68

# (name, sublabel, accent, centre-x-left, centre-y)
NODES = [
    ("raw_eda_file", "FILE", SKY, 30, 110), ("covariates", "RDS", MINT, 30, 260), ("raw_file", "FILE", SKY, 30, 410),
    ("raw_eda", "RDS", MINT, 390, 185), ("raw", "RDS", MINT, 390, 335),
    ("d_eda", "RDS", MINT, 750, 185), ("d", "RDS", MINT, 750, 335),
    ("fit_overall", "RDS", MINT, 1110, 85), ("cox_full", "RDS", MINT, 1110, 200),
    ("km_by_covariate", "RDS", MINT, 1110, 315), ("uni", "RDS", MINT, 1110, 430),
    ("fit_tx", "RDS", MINT, 1110, 545),
    ("report_inference", "RDS", AMBER, 1620, 85), ("zph", "RDS", MINT, 1620, 320),
    ("report_eda", "RDS", AMBER, 1620, 545),
]
POS = {n: (x, y) for n, _, _, x, y in NODES}
EDGES = [
    ("raw_eda_file", "raw_eda"), ("raw_eda", "d_eda"), ("raw_eda", "report_eda"),
    ("d_eda", "fit_overall"), ("d_eda", "km_by_covariate"), ("d_eda", "report_eda"),
    ("covariates", "uni"), ("raw_file", "raw"), ("raw", "d"),
    ("d", "fit_tx"), ("d", "cox_full"), ("d", "uni"),
    ("fit_overall", "report_eda"), ("km_by_covariate", "report_eda"),
    ("cox_full", "zph"), ("cox_full", "report_inference"), ("fit_tx", "report_inference"),
    ("uni", "report_inference"), ("zph", "report_inference"),
]
w_of = lambda n: max(300 if n.startswith("report") else NW, 64 + 15 * len(n) + 24)

out = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>',
       '<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
       '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>',
       f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#d)"/>',
       f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
       f'<path d="M0,0 L10,5 L0,10 z" fill="{EDGE}"/></marker>']
for a, b in EDGES:
    x1, y1 = POS[a]; x2, y2 = POS[b]
    x1 += w_of(a)
    out.append(f'<path d="M{x1},{y1} C{x1+70},{y1} {x2-70},{y2} {x2},{y2}" fill="none" stroke="{EDGE}" '
               f'stroke-width="2.5" marker-end="url(#arr)"/>')
for name, sub, col, x, y in NODES:
    w = w_of(name)
    out.append(f'<rect x="{x}" y="{y-NH//2}" width="{w}" height="{NH}" fill="{PANEL}" stroke="{col}" stroke-width="3"/>'
               f'<rect x="{x+16}" y="{y-17}" width="34" height="34" fill="{col}" opacity=".22"/>'
               f'<rect x="{x+16}" y="{y-17}" width="34" height="34" fill="none" stroke="{col}" stroke-width="2.5"/>'
               f'<rect x="{x+28}" y="{y-5}" width="10" height="10" fill="{col}"/>'
               f'<text x="{x+64}" y="{y-2}" font-size="24" font-weight="600" fill="{HEAD}">{html.escape(name)}</text>'
               f'<text x="{x+64}" y="{y+22}" font-size="15" fill="{MUTED}">{sub}</text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
text{{font-family:'IBM Plex Mono',monospace}}</style>
</head><body>{svg}</body></html>"""
pathlib.Path(__file__).with_name("_pipeline-graph.html").write_text(page, encoding="utf-8")
print("wrote _pipeline-graph.html")
