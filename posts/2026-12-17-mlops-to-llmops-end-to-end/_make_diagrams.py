# Draws the post's images: system.png (what runs where, the whole project) and thumbnail.png (numbers from _e2e_log/ and the series logs).
#   python _make_diagrams.py [system] [thumbnail]
import sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent


def system():
    d = Doc(1600, 980)
    d.panel(30, 30, 1540, 920, "the whole project: what runs where", SKY)
    d.text(70, 125, "Databricks Free Edition", "pix", AMBER)
    d.box(70, 145, 420, 470, AMBER, ["ingest (Auto Loader)", "data checks", "feature table", "train: LightGBM + MLflow",
                                     "promotion gate", "serving endpoint", "load test", "drift monitor"], head="churn pipeline")
    d.text(70, 660, "the MLOps side, weekly + daily", "note", MUTED)
    d.text(600, 125, "my laptop", "pix", LILAC)
    d.box(600, 145, 440, 170, LILAC, ["churn-api pods + autoscaler", "~Terraform: dev and prod", "~parts 1-2"], head="kind cluster")
    d.box(600, 345, 440, 130, LILAC, ["95 chunks of the docs", "~parts 4, 7"], head="Postgres + pgvector")
    d.box(600, 505, 440, 130, LILAC, ["qwen3.5:4b, nomic-embed-text", "~parts 3-7"], head="Ollama on the GPU")
    d.box(600, 665, 440, 220, MINT, ["rag.py   retrieve, answer", "eval.py  sets, graders, gate", "guard.py checks per answer",
                                     "monitor.py signals, weeks"], head="llm/ in churn-copilot")
    d.text(1150, 125, "outside", "pix", PINK)
    d.box(1150, 145, 380, 130, PINK, ["Haiku 5.5, Sonnet 5.5", "~part 6"], head="Claude API")
    d.box(1150, 345, 380, 170, SKY, ["retrieval gate on CPU", "on every docs change", "~parts 5, 7"], head="GitHub Actions")
    d.box(1150, 665, 380, 130, SKY, ["this series, as posts", "~and the book"], head="GitHub Pages")
    d.hline(490, 600, 230, AMBER)
    d.text(545, 210, "model", "note", AMBER, "middle")
    d.vline(820, 665, 640, MINT)            # llm/ -> Ollama (and Postgres above it)
    d.vline(820, 505, 480, LILAC)
    d.hline(1040, 1095, 775, MINT, head=False)  # llm/ -> Claude API, routed between the columns
    d.vline(1095, 775, 210, MINT, head=False)
    d.hline(1095, 1150, 210, MINT)
    d.text(1080, 195, "API", "note", MINT, "end")
    d.vline(1340, 520, 660, SKY)            # Actions publishes Pages
    d.text(1355, 600, "publishes", "note", SKY)
    d.shot("system")


def thumbnail():
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 8 · end to end", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, "one project, eight posts, every number measured", SKY)
    rows = [(310, "two fresh clones to a gated answer", "5 min", MINT), (390, "gate: bad prompt", "blocked", PINK),
            (470, "Haiku 5.5 per 1,000 answers", "$0.33", MINT), (550, "docs fell behind: refusals", "25% -> 70%", AMBER)]
    for y, label, val, c in rows:
        d.text(180, y, label, "big", c)
        d.text(1420, y, val, "big", c, "end")
    d.text(180, 750, "rented model, your metric", "title", HEAD)
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [system, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
