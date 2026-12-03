# Tiny exact-greedy XGBoost for one feature, plus drawing and GIF helpers.
# Shared by the _make_gifs.py scripts of the three "XGBoost by hand" posts.
# `python _xgb_core.py` checks it against the numbers real xgboost 3.2.1.1 prints in the posts.
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

DOSE = np.array([2.0, 8.0, 12.0, 16.0])
Y = np.array([-6.0, 4.0, 5.0, -5.0])
YC = np.array([0.0, 1.0, 1.0, 0.0])

C = dict(ink="#1f2937", muted="#9ca3af", pred="#2563eb", resid="#ea580c", tree="#16a34a",
         left="#7c3aed", right="#0891b2", bad="#dc2626", soft="#f3f4f6")

plt.rcParams.update({
    "font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#9ca3af", "axes.titleweight": "bold", "axes.titlesize": 13,
    "axes.titlelocation": "left", "figure.facecolor": "white", "text.color": C["ink"],
    "axes.labelcolor": C["ink"], "xtick.color": "#4b5563", "ytick.color": "#4b5563",
})


def sigmoid(f):
    return 1 / (1 + np.exp(-f))


def grad_hess(y, f, obj):
    if obj == "reg":                      # loss ½(y − f)²
        return f - y, np.ones_like(f)
    p = sigmoid(f)                        # log loss, f on the log-odds scale
    return p - y, p * (1 - p)


def similarity(G, H, lam):
    return G * G / (H + lam)


def is_leaf(n):
    return "left" not in n


def grow(x, g, h, idx, lam=0.0, depth=2, mcw=0.0):
    G, H = g[idx].sum(), h[idx].sum()
    node = dict(idx=idx, G=G, H=H, sim=similarity(G, H, lam), value=-G / (H + lam), tried=[])
    if depth == 0:
        return node
    u = np.unique(x[idx])
    best = None
    for t in (u[:-1] + u[1:]) / 2:        # candidate thresholds: midpoints, as xgboost's exact method
        L, R = idx[x[idx] < t], idx[x[idx] >= t]
        if h[L].sum() < mcw or h[R].sum() < mcw:
            continue
        sl = similarity(g[L].sum(), h[L].sum(), lam)
        sr = similarity(g[R].sum(), h[R].sum(), lam)
        gain = sl + sr - node["sim"]
        node["tried"].append(dict(t=t, sim_l=sl, sim_r=sr, gain=gain))
        if gain > 1e-9 and (best is None or gain >= best[0] - 1e-9):  # ties: xgboost keeps the last
            best = (gain, t, L, R)
    if best:
        node.update(gain=best[0], t=best[1],
                    left=grow(x, g, h, best[2], lam, depth - 1, mcw),
                    right=grow(x, g, h, best[3], lam, depth - 1, mcw))
    return node


def prune(n, gamma):
    """Bottom-up: drop a split whose gain < gamma, but only once both its children are leaves."""
    if is_leaf(n):
        return n
    n = dict(n, left=prune(n["left"], gamma), right=prune(n["right"], gamma))
    if is_leaf(n["left"]) and is_leaf(n["right"]) and n["gain"] < gamma:
        n = {k: v for k, v in n.items() if k not in ("left", "right", "t", "gain")}
    return n


def predict(n, x):
    x = np.asarray(x, float)
    if is_leaf(n):
        return np.full(x.shape, n["value"])
    return np.where(x < n["t"], predict(n["left"], x), predict(n["right"], x))


def boost(x, y, rounds, eta=0.3, lam=0.0, gamma=0.0, depth=2, base=0.5, obj="reg", mcw=0.0,
          subsample=1.0, seed=0):
    rng = np.random.default_rng(seed)
    f = np.full(len(y), float(base))
    trees, samples = [], []
    for _ in range(rounds):
        g, h = grad_hess(y, f, obj)
        idx = np.arange(len(y))
        if subsample < 1:
            idx = np.sort(rng.choice(len(y), int(round(subsample * len(y))), replace=False))
        t = prune(grow(x, g, h, idx, lam, depth, mcw), gamma)
        trees.append(t)
        samples.append(idx)
        f = f + eta * predict(t, x)
    return trees, samples


def model_at(x, trees, k, eta=0.3, base=0.5):
    """Prediction (margin) after the first k trees."""
    out = np.full(np.shape(x), float(base))
    for t in trees[:k]:
        out = out + eta * predict(t, x)
    return out


def splits(n):
    """Split nodes in pre-order."""
    return [] if is_leaf(n) else [n] + splits(n["left"]) + splits(n["right"])


def leaves(n):
    return [n] if is_leaf(n) else leaves(n["left"]) + leaves(n["right"])


# ---------- drawing ----------

def draw_tree(ax, n, split_label, leaf_label, style=None, dy=0.36, top=0.86, fs=12):
    """Draw a tree in axes coordinates [0, 1]. style(node) -> dict(ec, fc, alpha, ls)."""
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    style = style or (lambda node: {})

    n_leaves = len(leaves(n))
    counter = iter(range(n_leaves))

    def rec(m, d, parent=None, side=""):
        xm, y = m["_x"], top - d * dy
        st = dict(ec=C["ink"], fc="white", alpha=1.0, ls="-")
        st.update(style(m))
        if parent is not None:
            ax.plot([parent[0], xm], [parent[1] - 0.06, y + 0.06], color=C["muted"], lw=1.5,
                    alpha=st["alpha"], ls=st["ls"], zorder=1)
            ax.text((parent[0] + xm) / 2 + (-0.02 if side == "yes" else 0.02), (parent[1] + y) / 2,
                    side, ha="right" if side == "yes" else "left", va="center", fontsize=fs - 2,
                    color=C["muted"], alpha=st["alpha"])
        label = leaf_label(m) if is_leaf(m) else split_label(m)
        ax.text(xm, y, label, ha="center", va="center", fontsize=fs, alpha=st["alpha"], zorder=3,
                color=st.get("tc", C["ink"]), linespacing=1.35,
                bbox=dict(boxstyle="square,pad=0.45", fc=st["fc"], ec=st["ec"], lw=1.8,
                          ls=st["ls"], alpha=st["alpha"]))
        if not is_leaf(m):
            rec(m["left"], d + 1, (xm, y), "yes")
            rec(m["right"], d + 1, (xm, y), "no")

    def place(m):
        m["_x"] = pos_cache[id(m)]
        if not is_leaf(m):
            place(m["left"]); place(m["right"])

    pos_cache = {}

    def fill(m):  # leaves evenly spaced, each parent centred over its children
        if is_leaf(m):
            pos_cache[id(m)] = (next(counter) + 0.5) / n_leaves
        else:
            fill(m["left"]); fill(m["right"])
            pos_cache[id(m)] = (pos_cache[id(m["left"])] + pos_cache[id(m["right"])]) / 2

    fill(n); place(n)
    rec(n, 0)


def fig_image(fig):
    fig.canvas.draw()
    img = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
    plt.close(fig)
    return img


class Movie:
    def __init__(self):
        self.frames, self.ms = [], []

    def add(self, fig, ms):
        self.frames.append(fig_image(fig))
        self.ms.append(int(ms))

    def save(self, path, colors=128):
        sample = self.frames[:: max(1, len(self.frames) // 16)]
        w, h = sample[0].size
        mont = Image.new("RGB", (w, h * len(sample)))
        for i, f in enumerate(sample):
            mont.paste(f, (0, h * i))
        pal = mont.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
        q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in self.frames]
        q[0].save(path, save_all=True, append_images=q[1:], duration=self.ms, loop=0)
        print(path, len(q), "frames")


def ease(t):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(t, 0, 1))


if __name__ == "__main__":
    close = lambda a, b: np.allclose(a, b, atol=1e-3)
    trees, _ = boost(DOSE, Y, 2)
    assert close(model_at(DOSE, trees, 2), [-2.815, 2.54, 2.54, -2.305])
    assert close([s["gain"] for s in splits(trees[0])], [40.33333, 60.16667])
    assert close([s["gain"] for s in splits(trees[1])], [19.76333, 29.48166])
    assert close([s["t"] for s in splits(trees[0])], [5, 14])
    t50, _ = boost(DOSE, Y, 2, gamma=50)
    assert is_leaf(t50[1]) and close(0.3 * t50[1]["value"], -0.21)
    t1, _ = boost(DOSE, Y, 1, lam=1)
    assert close([s["gain"] for s in splits(t1[0])], [19.4875, 34.89584])
    assert close([0.3 * l["value"] for l in leaves(t1[0])], [-0.975, 0.8, -0.825])
    tc, _ = boost(DOSE, YC, 2, base=0, obj="clf")
    assert close(sigmoid(model_at(DOSE, tc, 2, base=0)), [0.2557, 0.7443, 0.7443, 0.2557])
    assert close([s["gain"] for s in splits(tc[1])], [0.7317489, 1.4634978])
    assert close([s["t"] for s in splits(tc[0])], [14, 5])
    print("all checks match xgboost")
