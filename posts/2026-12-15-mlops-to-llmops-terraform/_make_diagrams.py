# Draws the post's images from the real files: tf_layout.png (the roots and state in churn-copilot/infra, from
# _tf_log/08_prod.txt) and thumbnail.png (the HPA-vs-Terraform plan recorded in _tf_log/05_hpa_fight.txt).
#   python _make_diagrams.py [tf_layout] [thumbnail]
import sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "_tf_log"


def tf_layout():
    prod = (LOG / "08_prod.txt").read_text()
    assert "tfstate-default-churn-dev" in prod and "tfstate-default-churn-prod" in prod
    d = Doc(1400, 800)
    d.panel(30, 30, 1340, 740, "churn-copilot/infra · three roots, one module, state in the cluster", LILAC)
    d.box(70, 110, 380, 140, MUTED, ["~metrics-server (Helm)", "~terraform-state namespace", "~once per cluster"], head="infra/platform")
    d.box(510, 110, 380, 140, SKY, ["~churn-api module", "~1 to 3 pods"], head="infra/envs/dev")
    d.box(950, 110, 380, 140, MINT, ["~churn-api module", "~2 to 6 pods"], head="infra/envs/prod")
    d.box(510, 320, 820, 140, AMBER, ["~namespace, ConfigMap, Deployment (ignores replicas),",
                                      "~Service, HPA; the sizes are variables"], head="infra/modules/churn-api")
    d.vline(700, 252, 316)
    d.vline(1140, 252, 316)
    d.text(70, 540, "kind cluster", "head", HEAD)
    d.box(70, 560, 380, 150, MUTED, ["~kube-system:", "~  metrics-server", "~  tfstate-default-churn-platform"], head=None)
    d.box(510, 560, 380, 150, SKY, ["~churn-dev namespace", "~state: tfstate-default-", "~churn-dev (Secret + Lease)"], head=None)
    d.box(950, 560, 380, 150, MINT, ["~churn-prod namespace", "~state: tfstate-default-", "~churn-prod (Secret + Lease)"], head=None)
    d.vline(260, 252, 556)
    d.vline(700, 462, 556)
    d.vline(1140, 462, 556)
    d.text(70, 750, "Twin: databricks.yml with targets dev and prod; bundle deploy is the twin of terraform apply.", "note", MUTED)
    d.shot("tf_layout")


def thumbnail():
    fight = (LOG / "05_hpa_fight.txt").read_text()
    for s in ['~ replicas                  = "3" -> "1"', "Plan: 0 to add, 1 to change, 0 to destroy.", "cpu: 1035%/60%"]:
        assert s in fight, s
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 2 · terraform, one cluster, two environments", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, "terraform plan  (real run, kind)", LILAC)
    d.text(180, 300, "the autoscaler scaled churn-api to 3 pods under load", "big", AMBER)
    d.text(180, 380, "# module.churn_api.kubernetes_deployment_v1.api", "big", MUTED)
    d.text(180, 425, "  will be updated in-place", "big", MUTED)
    d.text(180, 505, '~ replicas = "3" -> "1"', "code", PINK)
    d.text(180, 590, "Plan: 0 to add, 1 to change, 0 to destroy.", "big", HEAD)
    d.text(180, 700, "fix: lifecycle { ignore_changes = [spec[0].replicas] }", "big", MINT)
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [tf_layout, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
