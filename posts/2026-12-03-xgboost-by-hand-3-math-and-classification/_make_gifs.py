# Builds the images of part 3: newton.gif, classification.gif, cover.png, subsample.gif and thumbnail.png.
# Regenerate with `python _make_gifs.py` from this folder (needs numpy, matplotlib, Pillow).
# Uses the from-scratch XGBoost in part 1's folder (_xgb_core.py), checked against real xgboost there.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "2026-12-03-xgboost-by-hand-1-sum-of-trees"))
import numpy as np
import matplotlib.pyplot as plt
from _xgb_core import DOSE, YC, C, boost, model_at, predict, leaves, sigmoid, Movie, ease

XS = np.linspace(0, 18, 721)


def newton_gif():
    """One leaf, two losses. Squared error: the quadratic is the loss itself. Log loss: it isn't."""
    r = np.array([3.5, 4.5])                       # the leaf {8, 12} of part 1
    y = np.array([1.0, 1, 1, 1, 1, 0])               # a leaf with five 1s and a 0, starting at log-odds 0
    w = np.linspace(-1.5, 6.5, 400)
    wl = np.linspace(-1.5, 3.5, 400)
    sq = lambda v: 0.5 * ((r[:, None] - v) ** 2).sum(0)
    ll = lambda v: np.log1p(np.exp(-(2 * y[:, None] - 1) * v)).sum(0)

    def quad(v0):
        p = np.full(len(y), sigmoid(v0))
        G, H = (p - y).sum(), (p * (1 - p)).sum()
        return G, H, lambda v: ll(np.array([v0]))[0] + G * (v - v0) + 0.5 * H * (v - v0) ** 2

    steps = [0.0]
    for _ in range(3):
        G, H, _q = quad(steps[-1])
        steps.append(steps[-1] - G / H)
    m = Movie()

    def draw(phase, a, k=0):
        lp = 2 if k else phase  # left panel stays finished during the log-loss steps
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.2))
        fig.subplots_adjust(left=0.06, right=0.98, top=0.78, bottom=0.25, wspace=0.2)
        a1.plot(w, sq(w), color=C["ink"], lw=3, label="loss")
        a1.set_title("squared error, residuals 3.5 and 4.5"); a1.set_xlabel("leaf output w")
        a1.set_ylim(-2, 40)
        a2.plot(wl, ll(wl), color=C["ink"], lw=3, label="loss")
        a2.set_title("log loss, labels 1, 1, 1, 1, 1, 0"); a2.set_xlabel("leaf output w (log-odds)")
        a2.set_ylim(2.2, 9.2)
        if lp >= 1:   # quadratic approximations at w = 0
            a1.plot(w, sq(w), color=C["resid"], lw=2.5, ls=(0, (5, 3)), alpha=a if lp == 1 else 1,
                    label="2nd-order Taylor at w = 0")
            a1.scatter([0], sq(np.array([0.0])), color=C["resid"], s=60, zorder=4)
        if lp >= 2:
            a1.scatter([4], sq(np.array([4.0])), color=C["tree"], s=120, zorder=5)
            a1.annotate("−G/H = 8/2 = 4.00\nthe exact minimum", (4, sq(np.array([4.0]))[0]), (4.3, 16),
                        color=C["tree"], fontsize=12, arrowprops=dict(arrowstyle="->", color=C["tree"]))
        a1.legend(frameon=False, loc="upper left", fontsize=10)
        for j in range(k + 1 if phase >= 1 else 0):
            v0 = steps[j]
            G, H, q = quad(v0)
            alpha = (a if (phase == 1 and j == k) else 1) * (1 if j == k else 0.25)
            a2.plot(wl, q(wl), color=C["resid"], lw=2.5, ls=(0, (5, 3)), alpha=alpha,
                    label="2nd-order Taylor" if j == 0 else None)
            a2.scatter([v0], ll(np.array([v0])), color=C["resid"], s=60, zorder=4, alpha=max(alpha, 0.4))
            if phase >= 2 or j < k:
                v1 = steps[j + 1]
                a2.scatter([v1], ll(np.array([v1])), color=C["tree"], s=90, zorder=5, alpha=1 if j == k else 0.4)
                if j == k:
                    a2.annotate(f"w = −G/H = {-G:g}/{H:g} = {v1:.3f}",
                                (v1, ll(np.array([v1]))[0]), (-0.4, 7.6), color=C["tree"], fontsize=12,
                                arrowprops=dict(arrowstyle="->", color=C["tree"]))
        a2.axvline(np.log(5), color=C["muted"], lw=1, ls=":")
        a2.text(np.log(5) - 0.05, 8.8, "true minimum: log 5 = 1.609", color=C["muted"], fontsize=10, ha="right")
        if phase >= 2:
            a2.text(-0.4, 6.3, "close to the true minimum, not on it:\nthe next tree continues from here",
                    color=C["muted"], fontsize=11)
        a2.legend(frameon=False, loc="lower left", fontsize=10)
        cap = ["A tree leaf picks one number w. Which w lowers the loss most?",
               "XGBoost replaces the loss by a parabola: L + G·w + ½·H·w²",
               "The parabola's minimum is w = −G/H: that is the leaf output"][min(phase, 2)]
        if k > 0:
            cap = "Log loss: each round is one more step (one more tree)"
        fig.text(0.06, 0.92, cap, fontsize=14, fontweight="bold", va="center")
        fig.text(0.06, 0.1, "G = sum of gradients, H = sum of hessians (2nd derivatives) of the rows in the leaf.",
                 fontsize=12)
        fig.text(0.06, 0.05, "With λ: w = −G/(H + λ). For squared error G = −Σ residuals and H = n.", fontsize=12)
        return fig

    m.add(draw(0, 1), 2500)
    for a in np.linspace(0.1, 1, 6):
        m.add(draw(1, a), 90)
    m.add(draw(1, 1), 1800)
    m.add(draw(2, 1), 3500)
    m.save("newton.gif")


def classification_gif():
    eta = 0.3
    trees, _ = boost(DOSE, YC, 30, eta=eta, base=0.0, obj="clf")
    m = Movie()

    def frame(k, caption, tree=None, scale=1.0, f_curve=None, show_resid=True, labels=False):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.0))
        fig.subplots_adjust(left=0.07, right=0.98, top=0.8, bottom=0.2, wspace=0.2)
        f_xs = model_at(XS, trees, k, eta, 0) if f_curve is None else f_curve
        f_pts = model_at(DOSE, trees, k, eta, 0)
        p = sigmoid(f_pts)
        a1.axhline(0, color="#d1d5db", lw=1)
        a1.plot(XS, f_xs, color=C["pred"], lw=3)
        if tree is not None:
            a1.plot(XS, scale * predict(tree, XS), color=C["tree"], lw=2.5, ls=(0, (5, 3)))
            if labels:
                for lf in leaves(tree):
                    xm = DOSE[lf["idx"]].mean()
                    v = scale * lf["value"]
                    a1.text(xm, v + (0.35 if v > 0 else -0.35), f"{v:+.2f}", color=C["tree"], ha="center",
                            va="center", fontsize=12, fontweight="bold", bbox=dict(fc="white", ec="none", pad=1))
        a1.set_xlim(0, 18); a1.set_ylim(-4, 4); a1.set_xticks(DOSE); a1.set_xlabel("dose")
        a1.set_title("log-odds f(x)  (green: the new tree)")
        a2.plot(XS, sigmoid(f_xs), color=C["pred"], lw=3)
        a2.scatter(DOSE, YC, color=C["ink"], s=70, zorder=4)
        if show_resid:
            for d, yv, pv in zip(DOSE, YC, p):
                a2.plot([d, d], [pv, yv], color=C["resid"], lw=2, ls=(0, (3, 2)))
                if labels:
                    a2.text(d + 0.3, (pv + yv) / 2, f"{yv - pv:+.3f}", color=C["resid"], fontsize=11, va="center")
        a2.set_xlim(0, 18); a2.set_ylim(-0.08, 1.08); a2.set_xticks(DOSE); a2.set_xlabel("dose")
        a2.set_title("probability p = 1 / (1 + e^(−f))")
        fig.text(0.07, 0.92, caption, fontsize=14, fontweight="bold", va="center")
        return fig

    m.add(frame(0, "Start: log-odds 0, so p = 0.5 for everyone. Residual = y − p", labels=True), 3000)
    for k in (1, 2):
        t = trees[k - 1]
        f0 = model_at(DOSE, trees, k - 1, eta, 0)
        p0 = sigmoid(f0)
        lf = leaves(t)
        detail = "   ".join(f"{(YC[l['idx']] - p0[l['idx']]).sum():+.3f}/{(p0[l['idx']] * (1 - p0[l['idx']])).sum():.3f}"
                           for l in lf)
        fig = frame(k - 1, f"Round {k}: leaf output = Σ residuals / Σ p(1 − p)", t, 1, labels=True)
        fig.text(0.07, 0.06, f"leaves: {detail}", fontsize=12, family="DejaVu Sans Mono", color=C["tree"])
        m.add(fig, 3500)
        for i, s in enumerate(np.linspace(0, 1, 7)):
            m.add(frame(k - 1, f"Round {k}: shrink by ε = 0.3", t, 1 - 0.7 * ease(s), labels=True),
                  1800 if i == 6 else 90)
        old, new = model_at(XS, trees, k - 1, eta, 0), model_at(XS, trees, k, eta, 0)
        for i, s in enumerate(np.linspace(0, 1, 8)):
            m.add(frame(k if i == 7 else k - 1, f"Round {k}: add it to the log-odds", t, eta,
                        f_curve=old + ease(s) * (new - old), labels=True), 3000 if i == 7 else 90)
    for k in range(3, 31):
        p = sigmoid(model_at(DOSE, trees, k, eta, 0))
        m.add(frame(k, f"Round {k}: p = {p[0]:.3f} for y = 0, {p[1]:.3f} for y = 1", trees[k - 1], eta),
              3500 if k == 30 else 300)
    m.save("classification.gif")


def cover_png():
    p = np.linspace(0.001, 0.999, 500)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.8, bottom=0.15, wspace=0.25)
    a1.plot(p, p * (1 - p), color=C["pred"], lw=3)
    for pv in (0.5, 0.9, 0.99):
        a1.scatter([pv], [pv * (1 - pv)], color=C["resid"], s=60, zorder=3)
        a1.annotate(f"p = {pv:g}: {pv * (1 - pv):.4g}", (pv, pv * (1 - pv)), (pv - 0.42, pv * (1 - pv) + 0.035),
                    fontsize=11, color=C["resid"], arrowprops=dict(arrowstyle="->", color=C["resid"]))
    a1.set_xlabel("predicted probability p"); a1.set_ylim(0, 0.3)
    a1.set_title("hessian of one row: p(1 − p)")
    pv = np.array([0.5, 0.7, 0.9, 0.95, 0.99])
    need = np.ceil(1 / (pv * (1 - pv)))
    a2.bar([f"{v:g}" for v in pv], need, color=C["pred"], width=0.6)
    for j, n in enumerate(need):
        a2.text(j, n + 2, f"{n:.0f}", ha="center", fontsize=12)
    a2.set_xlabel("predicted probability p of the rows"); a2.set_ylim(0, 115)
    a2.set_title("rows a leaf needs to reach a cover of 1")
    fig.text(0.07, 0.93, "Cover = Σ p(1 − p). min_child_weight = 1 (the default) is a minimum cover per leaf",
             fontsize=13.5, fontweight="bold", va="center")
    fig.savefig("cover.png", dpi=100)
    plt.close(fig)
    print("cover.png")


def subsample_gif():
    rng = np.random.default_rng(3)
    truth = lambda x: np.sin(x) + x / 4
    x = np.sort(rng.uniform(0, 10, 40)); y = truth(x) + rng.normal(0, 0.35, 40)
    xs = np.linspace(0, 10, 500)
    eta, R = 0.3, 25
    trees, samples = boost(x, y, R, eta=eta, lam=1, base=0, subsample=0.5, seed=11)
    m = Movie()
    for k in range(1, R + 1):
        idx = samples[k - 1]
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 6.4), gridspec_kw=dict(height_ratios=[1.4, 1]), sharex=True)
        fig.subplots_adjust(left=0.08, right=0.97, top=0.86, bottom=0.09, hspace=0.25)
        out = np.setdiff1d(np.arange(len(x)), idx)
        a1.scatter(x[out], y[out], s=45, facecolor="white", edgecolor=C["muted"], lw=1.5, label="left out this round")
        a1.scatter(x[idx], y[idx], s=45, color=C["ink"], label="sampled this round")
        a1.plot(xs, model_at(xs, trees, k - 1, eta, 0), color=C["pred"], lw=1.5, alpha=0.35)
        a1.plot(xs, model_at(xs, trees, k, eta, 0), color=C["pred"], lw=3, label=f"prediction after {k} trees")
        a1.set_ylim(-1.5, 4); a1.legend(frameon=False, loc="upper left", fontsize=10, ncol=3)
        f_prev = model_at(x, trees, k - 1, eta, 0)
        res = y - f_prev
        a2.axhline(0, color="#d1d5db", lw=1)
        a2.vlines(x[idx], 0, res[idx], color=C["resid"], lw=2)
        a2.scatter(x[out], res[out], s=20, facecolor="white", edgecolor=C["muted"])
        a2.plot(xs, predict(trees[k - 1], xs), color=C["tree"], lw=3)
        a2.set_ylim(-2.5, 3.5); a2.set_xlabel("x")
        a2.set_title(f"tree {k} sees only the sampled residuals (orange)", fontsize=12)
        fig.text(0.08, 0.94, f"subsample = 0.5: each tree gets a new random half of the rows  (round {k})",
                 fontsize=14, fontweight="bold", va="center")
        m.add(fig, 3000 if k == R else (1500 if k <= 2 else 600))
    m.save("subsample.gif")


def thumbnail():
    trees, _ = boost(DOSE, YC, 30, eta=0.3, base=0.0, obj="clf")
    fig, ax = plt.subplots(figsize=(16, 9))
    fig.subplots_adjust(left=0.06, right=0.97, top=0.72, bottom=0.1)
    for k, a in [(1, 0.3), (2, 0.5), (5, 0.7), (30, 1)]:
        ax.plot(XS, sigmoid(model_at(XS, trees, k, 0.3, 0)), color=C["pred"], lw=5, alpha=a)
    ax.scatter(DOSE, YC, s=320, color=C["ink"], zorder=3)
    ax.set_xticks(DOSE); ax.tick_params(labelsize=18); ax.set_ylim(-0.05, 1.05)
    ax.set_xlabel("dose", fontsize=20); ax.set_ylabel("probability", fontsize=20)
    fig.text(0.06, 0.86, "XGBoost by hand", fontsize=54, fontweight="bold")
    fig.text(0.06, 0.78, "part 3: gradients, hessians and classification", fontsize=30, color="#4b5563")
    fig.savefig("thumbnail.png", dpi=100)
    plt.close(fig)
    print("thumbnail.png")


if __name__ == "__main__":
    thumbnail()
    cover_png()
    newton_gif()
    classification_gif()
    subsample_gif()
