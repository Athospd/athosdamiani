# Builds the images of part 1: boosting.gif, anatomy.png, learning-rate.gif and thumbnail.png.
# Regenerate with `python _make_gifs.py` from this folder (needs numpy, matplotlib, Pillow).
# The model is the from-scratch XGBoost in _xgb_core.py, checked against real xgboost there.
import numpy as np
import matplotlib.pyplot as plt
from _xgb_core import DOSE, Y, C, boost, model_at, predict, leaves, draw_tree, Movie, ease

ETA, BASE = 0.3, 0.5
XS = np.linspace(0, 18, 721)
TREES, _ = boost(DOSE, Y, 20, eta=ETA)
SUB = "₀₁₂₃₄₅₆₇₈₉"
sub = lambda k: "".join(SUB[int(c)] for c in str(k))


def equation(k):
    terms = [f"0.3·tree{sub(i)}(x)" for i in range(1, min(k, 3) + 1)]
    if k > 3:
        terms = terms[:2] + ["…", f"0.3·tree{sub(k)}(x)"]
    return "f(x) = 0.5" + "".join(" + " + t for t in terms)


def frame(k_pred, caption, show_resid=False, tree=None, scale=1.0, label_leaves=False,
          f_curve=None, resid_labels=False):
    """Left: data and the prediction after k_pred trees. Right: residuals and the tree fitted to them."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.0))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.80, bottom=0.19, wspace=0.18)
    f_pts = model_at(DOSE, TREES, k_pred, ETA, BASE)
    f_xs = model_at(XS, TREES, k_pred, ETA, BASE) if f_curve is None else f_curve
    resid = Y - f_pts
    for a in (a1, a2):
        a.set_xlim(0, 18); a.set_ylim(-8, 7.5); a.set_xticks(DOSE); a.set_xlabel("dose")
        a.axhline(0, color="#d1d5db", lw=1, zorder=0)
    a1.set_title("prediction f(x)")
    a1.plot(XS, f_xs, color=C["pred"], lw=3, zorder=2)
    if show_resid:
        for d, yv, fv in zip(DOSE, Y, f_pts):
            a1.plot([d, d], [fv, yv], color=C["resid"], lw=2, ls=(0, (3, 2)), zorder=1)
    a1.scatter(DOSE, Y, s=70, color=C["ink"], zorder=3)
    a2.set_title("residuals y − f(x), and a tree fitted to them")
    if show_resid:
        a2.vlines(DOSE, 0, resid, color=C["resid"], lw=3)
        a2.scatter(DOSE, resid, s=70, color=C["resid"], zorder=3)
        if resid_labels:
            for d, r in zip(DOSE, resid):
                a2.text(d + 0.35, r, f"{r:+.2f}", color=C["resid"], fontsize=11, va="center")
    if tree is not None:
        a2.plot(XS, scale * predict(tree, XS), color=C["tree"], lw=3, zorder=2)
        if label_leaves:
            for lf in leaves(tree):
                xm = DOSE[lf["idx"]].mean()
                v = scale * lf["value"]
                a2.text(xm, v + (0.55 if v > 0 else -0.55), f"{v:+.2f}", color=C["tree"],
                        fontsize=12, fontweight="bold", ha="center", va="center",
                        bbox=dict(fc="white", ec="none", pad=1))
    fig.text(0.06, 0.93, caption, fontsize=15, fontweight="bold", va="center")
    fig.text(0.5, 0.035, equation(k_pred), fontsize=14, ha="center", color=C["pred"],
             family="DejaVu Sans Mono")
    return fig


def boosting_gif():
    m = Movie()
    m.add(frame(0, "Start: predict 0.5 for every dose"), 2200)
    for k in (1, 2):
        t = TREES[k - 1]
        m.add(frame(k - 1, f"Round {k}: residual = observed − predicted", True, resid_labels=True), 2600)
        m.add(frame(k - 1, f"Round {k}: a depth-2 tree fits the residuals", True, t,
                    label_leaves=True), 2600)
        for i, s in enumerate(np.linspace(0, 1, 9)):
            sc = 1 - (1 - ETA) * ease(s)
            m.add(frame(k - 1, f"Round {k}: shrink the tree by the learning rate ε = 0.3", True, t,
                        sc, label_leaves=True), 1800 if i == 8 else 90)
        old, new = model_at(XS, TREES, k - 1, ETA, BASE), model_at(XS, TREES, k, ETA, BASE)
        for i, s in enumerate(np.linspace(0, 1, 10)):
            curve = old + ease(s) * (new - old)
            fig = frame(k - 1 if i < 9 else k, f"Round {k}: add it to the prediction", True, t, ETA,
                        label_leaves=True, f_curve=curve)
            m.add(fig, 2200 if i == 9 else 90)
    for k in range(3, 21):
        mse = np.mean((Y - model_at(DOSE, TREES, k, ETA, BASE)) ** 2)
        m.add(frame(k, f"Round {k}   (mean squared error {mse:.2f})", True, TREES[k - 1], ETA),
              3500 if k == 20 else 450)
    m.save("boosting.gif")


def anatomy_png():
    fig = plt.figure(figsize=(12, 7.4))
    gs = fig.add_gridspec(2, 4, height_ratios=[1, 1.05], hspace=0.3, wspace=0.28,
                          left=0.05, right=0.98, top=0.93, bottom=0.08)
    split_lab = lambda n: f"dose < {n['t']:g}"
    for j, k in enumerate((1, 2)):
        ax = fig.add_subplot(gs[0, 2 * j: 2 * j + 2])
        draw_tree(ax, TREES[k - 1], split_lab,
                  lambda n: f"{n['value']:+.2f}\n× 0.3 = {ETA * n['value']:+.3f}", top=0.82, dy=0.34)
        ax.set_title(f"tree {k}, fitted to the residuals of round {k}", loc="center", fontsize=13)
    parts = [("0.5", lambda x: np.full_like(x, BASE), C["muted"]),
             ("+ 0.3 × tree₁(x)", lambda x: ETA * predict(TREES[0], x), C["tree"]),
             ("+ 0.3 × tree₂(x)", lambda x: ETA * predict(TREES[1], x), C["tree"]),
             ("= f(x)", lambda x: model_at(x, TREES, 2, ETA, BASE), C["pred"])]
    for j, (lab, fn, col) in enumerate(parts):
        ax = fig.add_subplot(gs[1, j])
        ax.axhline(0, color="#d1d5db", lw=1)
        ax.plot(XS, fn(XS), color=col, lw=3)
        vals = fn(DOSE)
        ax.scatter(DOSE, vals, color=col, s=40, zorder=3)
        for d, v in zip(DOSE, vals):
            ax.text(d, v + (0.45 if v >= 0 else -0.45), (f"{v:+.3f}" if j == 3 else f"{v:+.3g}"), ha="center", fontsize=10,
                    va="bottom" if v >= 0 else "top", color=col)
        if j == 3:
            ax.scatter(DOSE, Y, color=C["ink"], s=40, marker="x", zorder=3, label="observed y")
            ax.legend(loc="upper left", frameon=False, fontsize=10)
        ax.set_ylim(-7, 6); ax.set_xlim(0, 18); ax.set_xticks([0, 4, 8, 12, 16]); ax.set_xlabel("dose")
        ax.set_title(lab, loc="center", fontsize=15, color=col)
    fig.savefig("anatomy.png", dpi=100)
    plt.close(fig)
    print("anatomy.png")


def learning_rate_gif():
    rng = np.random.default_rng(7)
    truth = lambda x: np.sin(x) + x / 4
    x = np.sort(rng.uniform(0, 10, 60)); y = truth(x) + rng.normal(0, 0.45, 60)
    xt = np.linspace(0, 10, 400)
    etas, cols, R = [1.0, 0.3, 0.05], ["#dc2626", C["pred"], C["tree"]], 100
    fits = [boost(x, y, R, eta=e, lam=1, base=0)[0] for e in etas]
    curves = [[model_at(xt, tr, k, e, 0) for k in range(R + 1)] for tr, e in zip(fits, etas)]
    err = [[np.sqrt(np.mean((c - truth(xt)) ** 2)) for c in cs] for cs in curves]
    rounds = list(range(0, 21)) + list(range(22, R + 1, 3))
    m = Movie()
    for k in rounds:
        fig = plt.figure(figsize=(10.4, 6.6))
        gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.85], hspace=0.42, wspace=0.12,
                              left=0.06, right=0.98, top=0.86, bottom=0.09)
        for j, (e, col) in enumerate(zip(etas, cols)):
            ax = fig.add_subplot(gs[0, j])
            ax.scatter(x, y, s=14, color=C["muted"])
            ax.plot(xt, truth(xt), color=C["ink"], lw=1, ls="--")
            ax.plot(xt, curves[j][k], color=col, lw=2.5)
            ax.set_ylim(-1.8, 4.2); ax.set_title(f"ε = {e:g}", color=col, loc="center")
            if j:
                ax.set_yticklabels([])
        ax = fig.add_subplot(gs[1, :])
        for j, (e, col) in enumerate(zip(etas, cols)):
            ax.plot(range(k + 1), err[j][: k + 1], color=col, lw=2.5, label=f"ε = {e:g}")
            ax.scatter([k], [err[j][k]], color=col, s=30, zorder=3)
            best = int(np.argmin(err[j]))
            if k >= best:
                ax.scatter([best], [err[j][best]], s=90, facecolor="none", edgecolor=col, lw=2, zorder=4)
        ax.set_xlim(0, R); ax.set_ylim(0, 1.2); ax.set_xlabel("boosting round (number of trees)")
        ax.set_title("error against the true curve (circle: the best round)", fontsize=12)
        ax.legend(frameon=False, loc="upper right", ncol=3)
        fig.text(0.06, 0.94, f"Same data, same trees, three learning rates: round {k}", fontsize=15,
                 fontweight="bold", va="center")
        m.add(fig, 3500 if k == R else (1200 if k == 0 else 140))
    m.save("learning-rate.gif")


def thumbnail():
    fig, ax = plt.subplots(figsize=(16, 9))
    fig.subplots_adjust(left=0.06, right=0.97, top=0.75, bottom=0.1)
    ax.axhline(0, color="#d1d5db", lw=1.5)
    for k, a in [(0, 0.25), (1, 0.45), (2, 0.7), (20, 1)]:
        xs = XS[XS <= 17]
        ax.plot(xs, model_at(xs, TREES, k, ETA, BASE), color=C["pred"], lw=5, alpha=a)
        ax.text(17.3, model_at(np.array([17.0]), TREES, k, ETA, BASE)[0], f"{k} tree" + "s" * (k != 1),
                color=C["pred"], alpha=max(a, 0.5), fontsize=20, va="center")
    ax.scatter(DOSE, Y, s=320, color=C["ink"], zorder=3)
    ax.set_xlim(0, 19.5); ax.set_ylim(-7.5, 6.5); ax.set_xticks(DOSE); ax.tick_params(labelsize=18)
    ax.set_xlabel("dose", fontsize=20)
    fig.text(0.06, 0.88, "XGBoost by hand", fontsize=54, fontweight="bold")
    fig.text(0.06, 0.8, "part 1: a sum of small trees", fontsize=30, color="#4b5563")
    fig.savefig("thumbnail.png", dpi=100)
    plt.close(fig)
    print("thumbnail.png")


if __name__ == "__main__":
    anatomy_png()
    thumbnail()
    boosting_gif()
    learning_rate_gif()
