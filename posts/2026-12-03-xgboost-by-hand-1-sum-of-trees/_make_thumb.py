# Builds thumbnail.png for part 1 in the blog's style: the model after 0, 1, 2 and 20 trees.
# Regenerate: python _make_thumb.py, then
#   chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 --screenshot=thumbnail.png _thumb.html
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-03-xgboost-by-hand-1-sum-of-trees"))
import numpy as np
import matplotlib.pyplot as plt
from _xgb_core import DOSE, Y, YC, DARK, dark_axes, pixel_thumb, boost, model_at, predict, grow, sigmoid

fig, ax = plt.subplots(figsize=(13.6, 5.25), facecolor=DARK["panel"])
fig.subplots_adjust(left=0.05, right=0.9, top=0.95, bottom=0.12)
dark_axes(ax)
XS = np.linspace(0, 17, 681)
trees, _ = boost(DOSE, Y, 20)
for k, a in [(0, 0.25), (1, 0.45), (2, 0.7), (20, 1)]:
    ax.plot(XS, model_at(XS, trees, k), color=DARK["sky"], lw=4, alpha=a)
    ax.text(17.3, model_at(np.array([17.0]), trees, k)[0], f"{k} tree" + "s" * (k != 1),
            color=DARK["sky"], alpha=max(a, 0.6), fontsize=17, va="center", family="monospace")
ax.scatter(DOSE, Y, s=200, color=DARK["amber"], zorder=3)
ax.set_xlim(0, 19.6); ax.set_ylim(-7.5, 6.5); ax.set_xticks(DOSE); ax.axhline(0, color="#2a313a", lw=1)
fig.savefig(HERE / "_thumb-plot.png", dpi=150, facecolor=DARK["panel"])
pixel_thumb(HERE, 1, "a sum of small trees", DARK["sky"], "f(x) = 0.5 + 0.3·tree1(x) + 0.3·tree2(x) + …", "_thumb-plot.png")
