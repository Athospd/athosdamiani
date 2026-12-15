# Draws the post's images from the real files: k8s_objects.png (the manifests in churn-copilot/k8s) and
# thumbnail.png (the replica counts recorded in _k8s_log/08_hpa_watch.txt).
#   python _make_diagrams.py [k8s_objects] [thumbnail]
import re, sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent
K8S = pathlib.Path("C:/Users/ap_da/churn-copilot/k8s")


def k8s_objects():
    dep, hpa = (K8S / "deployment.yaml").read_text(), (K8S / "hpa.yaml").read_text()
    for s in ["replicas: 2", "maxUnavailable: 0", "cpu: 100m, memory: 256Mi", "limits: {memory: 512Mi}", "/ready", "/healthz"]:
        assert s in dep, s
    assert "minReplicas: 2" in hpa and "maxReplicas: 6" in hpa and "averageUtilization: 60" in hpa
    d = Doc(1400, 820)
    d.panel(30, 30, 1340, 760, "churn-copilot/k8s · what each object does, and its Databricks twin", SKY)
    d.box(70, 110, 380, 170, AMBER, ["~2 to 6 pods, aims at 60%", "~of the CPU request", "~twin: scale to zero /", "~workload size"], head="HorizontalPodAutoscaler")
    d.box(510, 110, 400, 170, SKY, ["~2 replicas of churn-api:0.1.0", "~update: 1 extra, 0 missing", "~twin: the endpoint config", "~+ moving @champion"], head="Deployment")
    d.box(970, 110, 360, 170, LILAC, ["~ARTIFACTS_DIR as an", "~environment variable", "~twin: the job parameters"], head="ConfigMap")
    d.hline(452, 506, 195)
    d.vline(710, 282, 336)
    d.vline(1150, 282, 336, head=False)
    d.hline(1150, 924, 336)
    for i in range(2):
        x = 510 + i * 220
        d.box(x, 340, 190, 150, MINT, ["~uvicorn :8000", "~100m CPU, 256Mi", "~max 512Mi"], head=f"pod {i + 1}")
    d.box(970, 350, 360, 150, MUTED, ["~/ready: send traffic?", "~/healthz: restart?", "~twin: the load test gate"], head="probes")
    d.hline(966, 926, 425)
    d.box(510, 570, 410, 130, PINK, ["~churn-api:80 → any ready pod", "~twin: the endpoint URL"], head="Service")
    d.vline(605, 566, 494)
    d.vline(825, 566, 494)
    d.box(70, 570, 380, 130, MUTED, ["~GET /predict/12399", "~p_churn 0.3896"], head="caller")
    d.hline(452, 506, 635)
    d.text(70, 750, "Kubernetes keeps the pods matching the spec. On Databricks, Model Serving does this for you.", "note", MUTED)
    d.shot("k8s_objects")


def thumbnail():
    rows = [l.split() for l in (HERE / "_k8s_log/08_hpa_watch.txt").read_text().splitlines()[2:]]
    seen, pts = set(), []
    for r in rows:  # first row at each replica count: cpu%, replicas, age
        if r[6] not in seen:
            seen.add(r[6]); pts.append((r[3].split("/")[0], int(r[6]), r[7]))
    assert [p[1] for p in pts] == [2, 4, 6], pts
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 1 · kubernetes, from a databricks person's view", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, "kubectl get hpa churn-api --watch  (real run, kind)", SKY)
    d.text(1430, 800, "one box = one replica (REPLICAS column); the load starts after the first row", "note", MUTED, "end")
    for j, (cpu, n, age) in enumerate(pts):
        y = 290 + j * 170
        d.text(170, y + 52, f"age {age}", "big", MUTED)
        d.text(370, y + 52, f"cpu {cpu}", "big", AMBER)
        for k in range(n):
            d.box(640 + k * 130, y, 100, 90, MINT, [])
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [k8s_objects, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
