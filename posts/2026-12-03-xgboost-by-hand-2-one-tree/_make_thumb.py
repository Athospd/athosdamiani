# Builds thumbnail.png for part 2 in the blog's style: the residuals and the first tree's splits.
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
r = Y - 0.5
t = grow(DOSE, -r, np.ones(4), np.arange(4))
ax.axhline(0, color="#2a313a", lw=1)
ax.vlines(DOSE, 0, r, color=DARK["amber"], lw=5)
ax.scatter(DOSE, r, s=200, color=DARK["amber"], zorder=3)
ax.plot(XS, predict(t, XS), color=DARK["mint"], lw=4)
for thr, g, c in [(5, 40.33, DARK["pink"]), (14, 60.17, DARK["lilac"])]:
    ax.axvline(thr, color=c, lw=2.5, ls=(0, (4, 3)))
    ax.text(thr + 0.25, 6.0, f"dose < {thr}\ngain {g}", color=c, fontsize=17, va="top", family="monospace")
ax.set_xlim(0, 17.5); ax.set_ylim(-7.5, 6.5); ax.set_xticks(DOSE)
fig.savefig(HERE / "_thumb-plot.png", dpi=150, facecolor=DARK["panel"])
pixel_thumb(HERE, 2, "how one tree is grown and pruned", DARK["mint"], "gain = sim(left) + sim(right) − sim(parent)", "_thumb-plot.png")
