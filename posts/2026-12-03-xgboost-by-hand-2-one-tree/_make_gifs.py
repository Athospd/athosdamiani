# Builds the images of part 2: split-search.gif, gamma.gif, lambda.gif and thumbnail.png.
# Regenerate with `python _make_gifs.py` from this folder (needs numpy, matplotlib, Pillow).
# Uses the from-scratch XGBoost in part 1's folder (_xgb_core.py), checked against real xgboost there.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "2026-12-03-xgboost-by-hand-1-sum-of-trees"))
import numpy as np
import matplotlib.pyplot as plt
from _xgb_core import DOSE, Y, C, grow, prune, predict, draw_tree, splits, leaves, is_leaf, Movie, ease

R = Y - 0.5                                  # residuals of round 1: -6.5, 3.5, 4.5, -5.5
XS = np.linspace(0, 18, 721)
ONES = np.ones(4)


def tree(lam=0.0, gamma=0.0):
    return prune(grow(DOSE, -R, ONES, np.arange(4), lam, 2), gamma)


def sim_text(idx, lam=0):
    r = R[idx]
    terms = " + ".join(f"{v:g}" for v in r).replace("+ -", "− ")
    return f"({terms})² / {len(r)} = {r.sum() ** 2 / (len(r) + lam):.2f}"


def residual_axes(ax, active=np.arange(4)):
    ax.set_xlim(0, 18); ax.set_ylim(-8, 7); ax.set_xticks(DOSE); ax.set_xlabel("dose")
    ax.axhline(0, color="#d1d5db", lw=1)
    col = [C["ink"] if i in active else "#d1d5db" for i in range(4)]
    ax.vlines(DOSE, 0, R, color=col, lw=3)
    ax.scatter(DOSE, R, color=col, s=70, zorder=3)
    for d, r, c in zip(DOSE, R, col):
        ax.text(d + 0.35, r, f"{r:+g}", color=c, fontsize=11, va="center")
    ax.set_title("residuals of round 1")


def split_search_gif():
    m = Movie()
    stages = [(np.arange(4), "the root (all 4 doses)"), (np.arange(1, 4), "the right node (dose ≥ 5)")]
    cands_all = [(5.0, 0), (10.0, 0), (14.0, 0), (10.0, 1), (14.0, 1)]
    gains = {}
    t_prev = 0.6
    for stage, (idx, label) in enumerate(stages):
        node = grow(DOSE, -R, ONES, idx, 0, 1)
        for c in node["tried"]:
            t = c["t"]
            L, Rr = idx[DOSE[idx] < t], idx[DOSE[idx] >= t]
            steps = list(np.linspace(0, 1, 7)) if t != t_prev else [1.0]
            for i, s in enumerate(steps):
                tt = t_prev + ease(s) * (t - t_prev)
                final = i == len(steps) - 1
                if final:
                    gains[(t, stage)] = c["gain"]
                fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.4), gridspec_kw=dict(width_ratios=[1.15, 1]))
                fig.subplots_adjust(left=0.06, right=0.98, top=0.78, bottom=0.32, wspace=0.22)
                residual_axes(a1, idx)
                if stage == 1:
                    a1.axvspan(0, 5, color=C["soft"], zorder=0)
                a1.axvline(tt, color=C["ink"], lw=2, ls=(0, (4, 3)))
                a1.text(tt, 6.4, f"dose < {tt:.0f}" if final else "", ha="center", fontsize=12,
                        fontweight="bold", bbox=dict(fc="white", ec="none", pad=1))
                if final:
                    for grp, col in ((L, C["left"]), (Rr, C["right"])):
                        a1.scatter(DOSE[grp], R[grp], s=150, facecolor="none", edgecolor=col, lw=2.5, zorder=4)
                    fig.text(0.06, 0.16, f"similarity left   = {sim_text(L)}", color=C["left"], fontsize=13,
                             family="DejaVu Sans Mono")
                    fig.text(0.06, 0.105, f"similarity right  = {sim_text(Rr)}", color=C["right"], fontsize=13,
                             family="DejaVu Sans Mono")
                    fig.text(0.06, 0.05, f"gain = {c['sim_l']:.2f} + {c['sim_r']:.2f} − {node['sim']:.2f} (parent)"
                             f" = {c['gain']:.2f}", fontsize=13, fontweight="bold", family="DejaVu Sans Mono")
                labels = [f"{'root' if s == 0 else 'right'}\ndose < {t_:g}" for t_, s in cands_all]
                vals = [gains.get(k, 0) for k in cands_all]
                cols = [C["muted"] if s != stage else C["pred"] for _, s in cands_all]
                a2.bar(range(5), vals, color=cols, width=0.65)
                for j, v in enumerate(vals):
                    if v:
                        a2.text(j, v + 1.2, f"{v:.2f}", ha="center", fontsize=11)
                a2.set_xticks(range(5)); a2.set_xticklabels(labels, fontsize=10)
                a2.set_ylim(0, 70); a2.set_title("gain of each candidate split")
                a2.axvline(2.5, color="#d1d5db", lw=1)
                fig.text(0.06, 0.92, f"Searching {label}: parent similarity = {sim_text(idx)}",
                         fontsize=14, fontweight="bold", va="center")
                m.add(fig, 3000 if final else 80)
            t_prev = t
        # announce the winner
        best = node["t"]
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.4), gridspec_kw=dict(width_ratios=[1.15, 1]))
        fig.subplots_adjust(left=0.06, right=0.98, top=0.78, bottom=0.32, wspace=0.22)
        residual_axes(a1, idx)
        a1.axvline(best, color=C["tree"], lw=3)
        vals = [gains.get(k, 0) for k in cands_all]
        cols = [C["tree"] if k == (best, stage) else (C["muted"]) for k in cands_all]
        a2.bar(range(5), vals, color=cols, width=0.65)
        for j, v in enumerate(vals):
            if v:
                a2.text(j, v + 1.2, f"{v:.2f}", ha="center", fontsize=11)
        a2.set_xticks(range(5))
        a2.set_xticklabels([f"{'root' if s == 0 else 'right'}\ndose < {t_:g}" for t_, s in cands_all], fontsize=10)
        a2.set_ylim(0, 70); a2.set_title("gain of each candidate split"); a2.axvline(2.5, color="#d1d5db", lw=1)
        fig.text(0.06, 0.92, f"Highest gain: split {label.split(' (')[0]} at dose < {best:g}", fontsize=14,
                 fontweight="bold", va="center", color=C["tree"])
        fig.text(0.06, 0.1, "dose < 5 leaves one point on the left, so that side can't split again."
                 if stage == 0 else "Depth 2 reached: the tree is done.", fontsize=13)
        m.add(fig, 2600)
        t_prev = best
    # the finished tree next to its step function
    full = tree()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.4), gridspec_kw=dict(width_ratios=[1.15, 1]))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.78, bottom=0.32, wspace=0.22)
    residual_axes(a1)
    a1.plot(XS, predict(full, XS), color=C["tree"], lw=3)
    draw_tree(a2, full, lambda n: f"dose < {n['t']:g}\ngain {n['gain']:.2f}",
              lambda n: f"output\n{n['value']:+.2f}", top=0.85, dy=0.36, fs=11)
    fig.text(0.06, 0.92, "Tree 1: each leaf outputs the mean residual of its doses (λ = 0)", fontsize=14,
             fontweight="bold", va="center")
    fig.text(0.06, 0.1, "output = sum of residuals / (number of residuals + λ)", fontsize=13,
             family="DejaVu Sans Mono")
    m.add(fig, 4000)
    m.save("split-search.gif")


def gamma_gif():
    full = tree()
    g_root, g_child = [s["gain"] for s in splits(full)]
    gammas = list(np.arange(0, 75.1, 1.5))
    holds = {0.0: 2500, 45.0: 3500, 61.5: 3500, 75.0: 3500}
    m = Movie()
    for gm in gammas:
        child_kept = g_child >= gm
        root_kept = child_kept or g_root >= gm
        pruned = tree(gamma=gm)

        def style(n):  # amber border: gain below γ, kept only because a split below it survives
            if is_leaf(n):
                return {}
            return dict(ec=C["tree"] if n["gain"] >= gm else "#d97706")

        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.6), gridspec_kw=dict(width_ratios=[1.1, 1]))
        fig.subplots_adjust(left=0.03, right=0.97, top=0.8, bottom=0.25, wspace=0.18)
        draw_tree(a1, pruned, lambda n: f"dose < {n['t']:g}\ngain {n['gain']:.2f}",
                  lambda n: f"output\n{n['value']:+.2f}", style=style, top=0.84, dy=0.36, fs=11)
        a2.barh([1, 0], [g_root, g_child], color=[(C["tree"] if g_root >= gm else "#d97706") if root_kept else C["bad"],
                                                    C["tree"] if child_kept else C["bad"]], height=0.5)
        a2.set_yticks([1, 0]); a2.set_yticklabels(["root\ndose < 5", "child\ndose < 14"])
        a2.axvline(gm, color=C["ink"], lw=2.5)
        a2.text(gm, 1.55, f"γ = {gm:g}", ha="center", fontsize=13, fontweight="bold", bbox=dict(fc="white", ec="none", pad=2))
        a2.set_xlim(0, 80); a2.set_ylim(-0.5, 1.75); a2.set_xlabel("gain")
        a2.spines["left"].set_visible(False)
        if root_kept and g_root < gm:
            a2.text(1.5, 1, "gain < γ, but kept:\nits child split survives", va="center", fontsize=11,
                    color="white", fontweight="bold")
        if not root_kept:
            msg = f"Both splits pruned: one leaf, output = mean residual = {pruned['value']:+.2f}"
        elif not child_kept:
            msg = "Child pruned. The root's gain is 40.33 ≥ γ, so it stays"
        elif g_root < gm:
            msg = "The root's gain is below γ, but pruning starts from the bottom"
        else:
            msg = "Every gain is above γ: nothing is pruned"
        fig.text(0.04, 0.92, f"γ = {gm:g}: {msg}", fontsize=13.5, fontweight="bold", va="center")
        fig.text(0.04, 0.12, "Rule: from the bottom up, remove a split if gain − γ < 0.", fontsize=13)
        fig.text(0.04, 0.06, "Stop at the first split you keep: its parents stay too.", fontsize=13)
        m.add(fig, holds.get(round(gm, 1), 110))
    m.save("gamma.gif")


def lambda_gif():
    lams = list(np.linspace(0, 10, 41))
    hist = []
    m = Movie()
    for lam in lams:
        t = tree(lam)
        vals = [lf["value"] for lf in leaves(t)]
        hist.append(vals)
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 5.2))
        fig.subplots_adjust(left=0.06, right=0.97, top=0.8, bottom=0.22, wspace=0.22)
        residual_axes(a1)
        a1.plot(XS, predict(tree(0), XS), color=C["tree"], lw=2, alpha=0.3)
        a1.plot(XS, predict(t, XS), color=C["tree"], lw=3)
        a1.set_title("residuals and the leaf outputs")
        H = np.array(hist)
        names = ["dose 2 (1 residual)", "doses 8, 12 (2 residuals)", "dose 16 (1 residual)"]
        cols = [C["left"], C["tree"], C["right"]]
        for j in range(3):
            a2.plot(lams[: len(hist)], H[:, j], color=cols[j], lw=2.5, label=names[j])
            a2.scatter([lam], [H[-1, j]], color=cols[j], s=40, zorder=3)
            a2.text(lam + 0.25, H[-1, j], f"{H[-1, j]:+.2f}", color=cols[j], fontsize=11, va="center")
        a2.axhline(0, color="#d1d5db", lw=1)
        a2.set_xlim(0, 11.5); a2.set_ylim(-7, 5); a2.set_xlabel("λ")
        a2.set_title("leaf output = Σ residuals / (n + λ)")
        a2.legend(frameon=False, fontsize=10, loc="lower right")
        g1, g2 = [s["gain"] for s in splits(t)]
        fig.text(0.06, 0.92, f"λ = {lam:.2f}: outputs shrink toward 0, small leaves faster", fontsize=14,
                 fontweight="bold", va="center")
        fig.text(0.06, 0.07, f"gains: dose < 5 → {g1:.2f}    dose < 14 → {g2:.2f}", fontsize=13,
                 family="DejaVu Sans Mono")
        m.add(fig, 2500 if lam in (0, 1) else (3500 if lam == 10 else 120))
    m.save("lambda.gif")


def thumbnail():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 9), gridspec_kw=dict(width_ratios=[1, 1.1]))
    fig.subplots_adjust(left=0.05, right=0.97, top=0.72, bottom=0.1, wspace=0.12)
    full = tree()
    residual_axes(a1); a1.set_title("")
    a1.plot(XS, predict(full, XS), color=C["tree"], lw=5)
    a1.tick_params(labelsize=16)
    draw_tree(a2, full, lambda n: f"dose < {n['t']:g}\ngain {n['gain']:.2f}",
              lambda n: f"{n['value']:+.2f}", top=0.82, dy=0.34, fs=20)
    fig.text(0.05, 0.86, "XGBoost by hand", fontsize=54, fontweight="bold")
    fig.text(0.05, 0.78, "part 2: how one tree is grown and pruned", fontsize=30, color="#4b5563")
    fig.savefig("thumbnail.png", dpi=100)
    plt.close(fig)
    print("thumbnail.png")


if __name__ == "__main__":
    thumbnail()
    split_search_gif()
    gamma_gif()
    lambda_gif()
