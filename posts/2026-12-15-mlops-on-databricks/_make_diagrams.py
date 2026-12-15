# Builds the section diagrams of the MLOps-on-Databricks post (map_jobs.png, features_timeline.png, ...).
# Data values come from _recompute.py, which rebuilds silver and gold locally and asserts they match Databricks.
# Task names, files, schedules and steps come from the repo (databricks.yml, .github/workflows/ci.yml, src/).
#   python _make_diagrams.py [name ...]    (default: all; writes _<name>.html and <name>.png via headless Chrome)
import datetime as dt, json, sys
from _svg import Doc, MINT, AMBER, PINK, SKY, LILAC, MUTED, HEAD, TEXT, LINE, BAR

REPO = "C:/Users/ap_da/Videos/mlops-databricks/pipeline"


def map_jobs():
    yml = open(f"{REPO}/databricks.yml", encoding="utf-8").read()
    assert '"0 0 3 ? * SUN"' in yml and '"0 0 2 * * ?"' in yml and "default: PAUSED" in yml
    d = Doc(1400, 640)
    d.panel(30, 30, 1340, 580, "databricks.yml · two Lakeflow Jobs", SKY)
    d.text(70, 116, "both jobs start with", "note", MUTED)
    shared = [("ingest", "src/ingest.py"), ("check_silver", "src/checks.py silver"),
              ("features", "src/features.py"), ("check_gold", "src/checks.py gold")]
    for i, (t, f) in enumerate(shared):
        y = 130 + i * 104
        d.box(70, y, 300, 74, MUTED, ["~" + f], head=t)
        if i:
            d.vline(220, y - 28, y - 4)
    d.hline(372, 420, 479, head=False)
    d.vline(420, 479, 207, head=False)
    d.vline(420, 479, 437, head=False)
    rows = [(207, SKY, "churn_pipeline · weekly, Sunday 03:00 UTC",
             [("train", "src/train.py"), ("validate", "src/validate.py"), ("serve", "src/serve.py"), ("load_test", "src/load_test.py")]),
            (437, MINT, "churn_daily · daily, 02:00 UTC", [("score", "src/score.py"), ("monitor", "src/monitor.py")])]
    for ym, col, label, tasks in rows:
        d.text(465, ym - 52, label, "head", col)
        d.hline(420, 463, ym)
        for j, (t, f) in enumerate(tasks):
            x = 465 + j * 225
            d.box(x, ym - 37, 200, 74, col, ["~" + f], head=t)
            if j:
                d.hline(x - 25, x - 4, ym)
    d.text(70, 580, "Both schedules ship paused. The targets dev, staging and prod run the same tasks, "
                    "each on its own catalog.", "note", MUTED)
    d.shot("map_jobs")


def features_timeline():
    import _recompute as r
    inv = [(i, t) for i, t, ret in r.q("SELECT invoice, min(invoice_ts), bool_or(is_return) FROM lines "
                                         "WHERE customer_id = 12399 GROUP BY 1 ORDER BY 2") if not ret]
    snap = dt.date(2011, 3, 1)
    (rec, o90, o365, basket, ten), = r.q("SELECT recency_days, orders_90d, orders_365d, avg_basket_365d, tenure_days "
                                          "FROM features WHERE customer_id = 12399 AND snapshot_date = DATE '2011-03-01'")
    (churn,), = r.q("SELECT churn FROM labels WHERE customer_id = 12399 AND snapshot_date = DATE '2011-03-01'")
    assert (rec, o90, o365, churn) == (102, 0, 3, 0)
    t0, t1 = dt.date(2010, 2, 1), dt.date(2011, 9, 30)
    X0, X1 = 90, 1320

    def X(day):
        return round(X0 + (X1 - X0) * (day - t0).days / (t1 - t0).days)

    d = Doc(1400, 720)
    d.panel(30, 30, 1340, 660, "customer 12399 · snapshot 2011-03-01", MINT)
    AX = 420
    d.rect(X0, AX - 1, X1 - X0, 3, LINE)
    for m in range(0, 20, 3):  # month ticks
        day = dt.date(2010 + (1 + m) // 12, (1 + m) % 12 + 1, 1)
        d.rect(X(day), AX - 6, 2, 12, LINE)
        d.text(X(day), AX + 36, day.strftime("%Y-%m"), "note", MUTED, "middle")
    # windows
    lo, lo90, hi = snap - dt.timedelta(365), snap - dt.timedelta(90), snap + dt.timedelta(90)

    def bracket(a, b, y, col, label, anchor="middle", lx=None):
        d.rect(X(a), y, X(b) - X(a), 4, col)
        d.rect(X(a), y, 4, 16, col)
        d.rect(X(b) - 4, y, 4, 16, col)
        d.text(lx if lx is not None else (X(a) + X(b)) // 2, y - 12, label, "small", col, anchor)

    bracket(lo, snap, 140, SKY, f"features: the 365 days before → {o365} orders")
    bracket(lo90, snap, 210, LILAC, f"last 90 days → {o90} orders", "end", X(snap) - 16)
    bracket(snap, hi, 140, PINK, "label: an order in the next 90 days?", "start", X(snap) + 16)
    d.rect(X(snap) - 2, 110, 4, AX - 110 + 10, MINT)
    d.text(X(snap) + 10, AX - 16, "snapshot", "note", MINT)
    # recency
    last = max(t for _, t in inv if t.date() < snap).date()
    d.hline(X(snap) - 4, X(last), 290, AMBER)
    d.text((X(last) + X(snap)) // 2, 278, f"{rec} days since the last order", "small", AMBER, "middle")
    for k, (_, t) in enumerate(inv):
        x = X(t.date())
        col = PINK if snap <= t.date() < hi else AMBER
        d.rect(x - 9, AX - 9, 18, 18, col)
        d.text(x, AX + (70 if k % 2 == 0 else 96), t.strftime("%Y-%m-%d"), "note", col, "middle")
    d.text(X(snap) + 220, 186, "yes, 2011-03-23 → churn = 0", "small", PINK, "middle")
    # the row this becomes
    vals = [("recency_days", rec), ("orders_90d", o90), ("orders_365d", o365), ("avg_basket_365d", f"{basket:.2f}"),
            ("tenure_days", ten), ("churn", churn)]
    d.text(70, 568, "the row in gold.customer_features (+ gold.churn_labels):", "note", MUTED)
    for i, (k, v) in enumerate(vals):
        x = 70 + i * 212
        d.box(x, 590, 196, 70, PINK if k == "churn" else LINE, [str(v)], head=None)
        d.text(x + 16, 650, k, "note", MUTED)
    d.shot("features_timeline")


def train_split():
    import _recompute as r
    R = json.loads((r.SRC / "real_numbers.json").read_text())["training"]
    months = r.q("SELECT snapshot_date, count(*) FROM labels GROUP BY 1 ORDER BY 1")
    nv = 3
    assert sum(n for _, n in months[:-nv]) == R["n_train"] and sum(n for _, n in months[-nv:]) == R["n_valid"]
    d = Doc(1400, 760)
    d.panel(30, 30, 1340, 700, "train.py · time split, tuning, registration", SKY)
    X0, BW, GAP, BASE, TOP = 90, 56, 18, 400, 170
    mx = max(n for _, n in months)
    for i, (m, n) in enumerate(months):
        x = X0 + i * (BW + GAP)
        h = round((BASE - TOP) * n / mx)
        col = AMBER if i >= len(months) - nv else SKY
        d.rect(x, BASE - h, BW, h, col)
        if i % 2 == 0 or i == len(months) - 1:
            d.text(x + BW // 2, BASE + 30, m.strftime("%Y-%m"), "note", MUTED, "middle")
    xt1 = X0 + (len(months) - nv) * (BW + GAP) - GAP
    xv0, xv1 = xt1 + GAP, X0 + len(months) * (BW + GAP) - GAP
    d.text(X0, 120, f"train: {R['n_train']:,} rows, {len(months) - nv} monthly snapshots", "small", SKY)
    d.text(xv1, 120, f"validation: {R['n_valid']:,} rows", "small", AMBER, "end")
    d.text(xv1, 150, f"last {nv} labelled months, {R['valid_churn_rate']:.0%} churn", "note", AMBER, "end")
    d.text(X0, 150, "rows per snapshot (customers with an order in the year before)", "note", MUTED)
    steps = [(SKY, f"{R['optuna_trials']} Optuna trials", ["~each one an MLflow", "~child run with its AUC"]),
             (SKY, "refit the best", [f"~valid AUC {R['lgbm_optuna_auc']:.3f}", f"~recency alone {R['baseline_auc_recency']:.3f}"]),
             (SKY, "fe.log_model", ["~the model + its", "~feature lookups"]),
             (MINT, "Unity Catalog", ["~churn_model vN", "~alias @challenger"])]
    for j, (col, head, lines) in enumerate(steps):
        x = 90 + j * 310
        d.box(x, 500, 270, 130, col, lines, head=head)
        if j:
            d.hline(x - 38, x - 6, 565)
    d.text(90, 690, "Months are snapshots; a label needs 90 days of future data, so the last labelled month is "
                    f"{months[-1][0]:%Y-%m}.", "note", MUTED)
    d.shot("train_split")


def gate_flow():
    gate = open(f"{REPO}/src/gate.py", encoding="utf-8").read()
    assert "MAX_AUC_DROP = 0.005" in gate
    d = Doc(1400, 700)
    d.panel(30, 30, 1340, 640, "validate.py + gate.py · the promotion gate", AMBER)
    d.box(70, 110, 300, 150, MUTED, ["~the last 3 labelled", "~months, same rows", "~for both models"], head="churn_labels")
    d.box(450, 100, 330, 74, SKY, ["~score_batch(@challenger)"], head="challenger")
    d.box(450, 200, 330, 74, LILAC, ["~score_batch(@champion)"], head="champion")
    d.hline(372, 446, 137)
    d.hline(372, 446, 237)
    d.box(860, 120, 470, 130, MUTED, ["~a probability for every row?", "~no: the task fails here"], head="sanity check")
    d.hline(782, 856, 185)
    d.box(70, 340, 760, 150, AMBER, ["no champion yet:  challenger AUC > recency-alone AUC",
                                      "otherwise:        challenger AUC ≥ champion AUC − 0.005"], head="decide()  (gate.py)")
    d.vline(1095, 252, 300, head=False)
    d.hline(1095, 600, 300, head=False)
    d.vline(600, 300, 336)
    d.box(900, 330, 430, 74, MINT, ["~champion → the challenger's version"], head="yes: move the alias")
    d.box(900, 430, 430, 74, PINK, ["~the old champion keeps serving"], head="no: keep champion")
    d.hline(832, 896, 367)
    d.hline(832, 896, 467)
    d.text(70, 560, "Everything downstream asks for @champion, never for a version number.", "small", TEXT)
    d.text(70, 596, "Rolling back = moving the alias back, then rerunning serve.py.", "small", TEXT)
    d.text(70, 640, "gate.py has no Spark and no MLflow, so tests/test_gate.py checks the rule on every pull request.",
           "note", MUTED)
    d.shot("gate_flow")


def cicd_flow():
    ci = open(f"{REPO}/.github/workflows/ci.yml", encoding="utf-8").read()
    for s_ in ["pytest -q tests", "bundle validate", "bundle deploy", "bundle run churn_pipeline", "bundle run churn_daily",
               "serving-endpoints delete churn-staging", "cancel-in-progress: false", 'java-version: "17"']:
        assert s_ in ci, s_
    d = Doc(1400, 720)
    d.panel(30, 30, 1340, 660, ".github/workflows/ci.yml · one workflow, two triggers", LILAC)
    deploy = ["~bundle validate", "~bundle deploy", "~bundle run churn_pipeline", "~bundle run churn_daily"]
    for y, col, trig, tgt, extra in [(110, SKY, "pull request", "staging", True), (400, MINT, "push to main", "prod", False)]:
        d.box(70, y + 40, 220, 74, col, ["~any branch" if extra else "~after a merge"], head=trig)
        d.hline(292, 336, y + 77)
        d.box(340, y + 10, 300, 134, MUTED, ["~Python 3.12, Java 17", "~local Spark 3.5", "~pytest tests/"], head="test")
        d.hline(642, 686, y + 77)
        d.box(690, y - 10, 330, 194, col, deploy, head=f"deploy → {tgt}")
        if extra:
            d.hline(1022, 1066, y + 77)
            d.box(1070, y + 10, 260, 134, PINK, ["~delete the staging", "~endpoint, always", "~(frees a slot)"],
                  head="clean up")
    d.text(70, 626, "Auth: a service principal (OAuth machine-to-machine), its ID and secret in GitHub secrets.", "note", MUTED)
    d.text(70, 654, "A new run on the same branch waits for the running one: a deploy is never cancelled halfway.", "note", MUTED)
    d.shot("cicd_flow")


def serving_paths():
    d = Doc(1400, 760)
    d.panel(30, 30, 1340, 700, "score.py + serve.py · two ways to use the champion", MINT)
    d.text(70, 120, "batch, every day (score.py)", "head", SKY)
    d.box(70, 140, 270, 104, MUTED, ["~asks @champion", "~for its version"], head="registry")
    d.box(390, 140, 290, 104, MUTED, ["~customer + snapshot", "~of the latest month"], head="keys only")
    d.box(730, 140, 270, 104, SKY, ["~joins the features", "~like in training"], head="score_batch")
    d.box(1050, 140, 280, 104, MINT, ["~+ model_version", "~+ scored_at"], head="churn_predictions")
    for x in (342, 682, 1002):
        d.hline(x, x + 44, 192)
    d.text(1330, 280, "a rerun deletes that snapshot first, then appends", "note", MUTED, "end")
    d.text(70, 360, "real time (serve.py)", "head", AMBER)
    d.box(70, 380, 270, 104, MUTED, ["~change data feed", "~turned on"], head="customer_features")
    d.box(390, 380, 290, 104, AMBER, ["~publish_table", "~(TRIGGERED)"], head="online store")
    d.box(730, 380, 270, 134, AMBER, ["~serves @champion's", "~version, Small,", "~scales to zero"], head="endpoint")
    d.box(1050, 380, 280, 134, LILAC, ["~sends customer_id", "~+ snapshot_date,", "~gets P(churn)"], head="caller")
    d.hline(342, 386, 432)
    d.hline(682, 726, 432)
    d.hline(1046, 1004, 432)
    d.hline(1004, 1046, 482)
    d.box(70, 570, 1260, 110, PINK, ["~300 real customer IDs, 4 at a time, after warm-up calls; the first request is recorded apart.",
                                      "~Results go to ml.latency_checks; the task fails if p99 > 500 ms."], head="load_test.py, right after serve")
    d.shot("serving_paths")


def monitor_flow():
    mon = open(f"{REPO}/src/monitor.py", encoding="utf-8").read()
    assert "AGGREGATION_GRANULARITY_1_MONTH" in mon and "_profile_metrics" in mon
    d = Doc(1400, 660)
    d.panel(30, 30, 1340, 600, "monitor.py · data profiling on the predictions", PINK)
    d.box(70, 130, 300, 104, MINT, ["~one row per customer", "~and snapshot"], head="churn_predictions")
    d.box(440, 100, 420, 190, PINK, ["~time series on snapshot_date,", "~1-month granularity; created", "~once, then refreshed after", "~each scoring run"],
          head="data profiling")
    d.hline(372, 436, 182)
    outs = [("_profile_metrics", "~each feature + P(churn), by month"), ("_drift_metrics", "~how far each month moved"),
            ("dashboard", "~Shared/churn-monitoring/<catalog>")]
    for i, (h, l) in enumerate(outs):
        y = 105 + i * 70
        d.box(930, y, 400, 58, MUTED, [], head=None)
        d.text(946, y + 26, h, "small", HEAD)
        d.text(946, y + 48, l[1:], "note", MUTED)
        d.hline(862, 926, y + 29)
    d.box(70, 350, 1260, 118, LILAC, ["~90 days after a snapshot, the real outcome is known: join it to the predictions and measure",
                                       "~the model in production. This dataset ends before that day comes."],
          head="the check that matters most: labels", dashed=True)
    d.box(70, 500, 1260, 90, SKY, ["~weekly retraining; a new model is a challenger and goes through the same gate"],
          head="closing the loop")
    d.shot("monitor_flow")


ALL = {f.__name__: f for f in [map_jobs, features_timeline, train_split, gate_flow, cicd_flow, serving_paths, monitor_flow]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
