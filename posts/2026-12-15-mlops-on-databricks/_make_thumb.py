# Builds _thumb.html, the 1600x900 thumbnail for the MLOps-on-Databricks post: the "a loop, not a line" frame of
# the video (the map of the pipeline, with monitoring feeding back into training) and two real results.
# Regenerate:
#   1. python _make_thumb.py frame   (needs the video at VIDEO; writes _loop_frame.png, cropped to the diagram)
#   2. python _make_thumb.py         (writes _thumb.html)
#   3. chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#        --screenshot=<absolute path>/thumbnail.png file:///<absolute path>/_thumb.html
#      (with relative paths, Chrome read _thumb.html as a host name and wrote no file)
# Numbers: real_numbers.json of the video (MLflow experiment and latency_checks table of churn_dev, 2026-12-11).
import base64, html, io, json, pathlib, subprocess, sys

W, H = 1600, 900
BG, PANEL, BAR = "#0b0d10", "#12161b", "#10141a"
TEXT, HEAD, MUTED = "#cfd5dc", "#eef1f4", "#7c8692"
MINT, AMBER, PINK, SKY, LILAC = "#6ee7a0", "#f2b84b", "#ff7eb6", "#6cc4ff", "#b69cff"
here = pathlib.Path(__file__).parent
SRC = pathlib.Path("C:/Users/ap_da/Videos/mlops-databricks/source")
VIDEO, NUMS = SRC / "mlops-databricks-full.mp4", SRC / "real_numbers.json"
FRAME = here / "_loop_frame.png"

if sys.argv[1:] == ["frame"]:
    import imageio_ffmpeg
    from PIL import Image
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-ss", "80", "-i", str(VIDEO),
                          "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    Image.open(io.BytesIO(raw)).crop((60, 330, 1890, 930)).save(FRAME)
    sys.exit()

R = json.loads(NUMS.read_text())
auc, base, p99 = R["training"]["lgbm_optuna_auc"], R["training"]["baseline_auc_recency"], R["latency"]["p99_ms"]
assert (round(auc, 3), round(base, 3), round(p99)) == (0.803, 0.744, 101)   # the values quoted in the post
img = base64.b64encode(FRAME.read_bytes()).decode()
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


rect(0, 0, W, H, BG)
out.append('<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>')
rect(0, 0, W, H, "url(#d)")
text(W // 2, 92, "mlops on databricks", "title", HEAD, "middle")
text(W // 2, 142, "a churn model from raw files to an API, end to end", "sub", MUTED, "middle")

PX, PY, PW = 80, 190, 1440
IW = PW - 40
IH = round(IW * 600 / 1830)
panel(PX, PY, PW, IH + 90, "churn-mlops-databricks · the map", SKY)
out.append(f'<image x="{PX + 20}" y="{PY + 68}" width="{IW}" height="{IH}" href="data:image/png;base64,{img}"/>')

y = PY + IH + 90 + 62
text(PX + PW // 4, y, f"validation AUC {auc:.3f}", "num", MINT, "middle")
text(PX + PW // 4, y + 40, f"recency alone: {base:.3f}", "small", MUTED, "middle")
text(PX + 3 * PW // 4, y, f"endpoint p99 {p99:.0f} ms", "num", AMBER, "middle")
text(PX + 3 * PW // 4, y + 40, "300 real requests, 4 at a time", "small", MUTED, "middle")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'shape-rendering="crispEdges">{"".join(out)}</svg>')
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:64px Silkscreen,monospace}} .sub{{font:500 26px 'IBM Plex Mono',monospace}}
.lbl{{font:600 24px 'IBM Plex Mono',monospace}} .num{{font:600 36px 'IBM Plex Mono',monospace}}
.small{{font:500 22px 'IBM Plex Mono',monospace}}</style>
</head><body>{svg}</body></html>"""
(here / "_thumb.html").write_text(page, encoding="utf-8")
print(y + 40)
