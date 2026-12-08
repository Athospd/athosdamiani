# Crop pipeline-graph.png from _pipeline-graph-raw.png (the {targetsboard}
# screenshot made by _board.R): keep the bounding box of the dark-green
# target nodes on the canvas, with a small padding.
# Run: python posts/2026-12-08-disease-survival-analysis/_crop_graph.py
from PIL import Image
import pathlib

here = pathlib.Path(__file__).parent
img = Image.open(here / "_pipeline-graph-raw.png").convert("RGB")
w, h = img.size
px = img.load()

xs, ys = [], []
x0, x1 = int(w * 0.10), int(w * 0.88)   # canvas only: drop left panel + legend
y0, y1 = int(h * 0.15), int(h * 0.75)
for y in range(y0, y1, 4):
    for x in range(x0, x1, 4):
        r, g, b = px[x, y]
        if r < 95 and g < 135 and g > r + 18 and g > b + 18:  # dark-green node
            xs.append(x); ys.append(y)

pad = 60
box = (max(0, min(xs) - pad), max(0, min(ys) - pad),
       min(w, max(xs) + pad), min(h, max(ys) + pad))
img.crop(box).save(here / "pipeline-graph.png")
print("cropped", box, "from", img.size)
