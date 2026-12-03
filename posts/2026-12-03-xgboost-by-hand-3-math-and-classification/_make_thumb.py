# Builds thumbnail.png for part 3 in the blog's style: predicted probabilities after 1, 2, 5 and 30 trees.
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
trees, _ = boost(DOSE, YC, 30, base=0.0, obj="clf")
for k, a in [(1, 0.3), (2, 0.5), (5, 0.75), (30, 1)]:
    p = sigmoid(model_at(XS, trees, k, base=0))
    ax.plot(XS, p, color=DARK["pink"], lw=4, alpha=a)
    ax.text(17.3, p[-1], f"{k} tree" + "s" * (k != 1), color=DARK["pink"], alpha=max(a, 0.6), fontsize=17,
            va="center", family="monospace")
ax.scatter(DOSE, YC, s=200, color=DARK["amber"], zorder=3)
ax.set_xlim(0, 19.6); ax.set_ylim(-0.06, 1.06); ax.set_xticks(DOSE); ax.set_yticks([0, 0.5, 1])
fig.savefig(HERE / "_thumb-plot.png", dpi=150, facecolor=DARK["panel"])
pixel_thumb(HERE, 3, "gradients, hessians, classification", DARK["pink"], "leaf = Σ(y − p) / (Σ p(1 − p) + λ)", "_thumb-plot.png")
