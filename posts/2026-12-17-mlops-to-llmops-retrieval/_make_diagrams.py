# Draws the post's images from the real run logs in _rag_log/ (copied from churn-copilot/llm/logs and llm/runs):
# retrieval.png (hit@3 per search method and question kind) and thumbnail.png.
#   python _make_diagrams.py [retrieval] [thumbnail]
import json, re, sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "_rag_log"


def results(table="chunks"):
    """{method: {"exact": (hits, n), "paraphrase": (hits, n), "all": (hits, n)}} from retrieve.txt."""
    out = {}
    for line in (LOG / "retrieve.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(rf"{table}\s+(\w+)\s+n=(\d+).*?hit@3 (\d+)/\d+.*exact hit@3 (\d+)/(\d+)\s+paraphrase hit@3 (\d+)/(\d+)", line)
        if m:
            how, n, h3, e, en, p, pn = m.groups()
            out[how] = {"all": (int(h3), int(n)), "exact": (int(e), int(en)), "paraphrase": (int(p), int(pn))}
    assert set(out) == {"vector", "fulltext", "hybrid"}, out
    return out


def answers():
    return [json.loads(l) for l in (LOG / "answer-chunks-vector-k4.jsonl").read_text(encoding="utf-8").splitlines()]


def retrieval():
    r = results()
    d = Doc(1400, 760)
    d.panel(30, 30, 1340, 700, "is the right chunk in the top 3? · 26 questions, 69 chunks", SKY)
    colors = {"vector": SKY, "fulltext": AMBER, "hybrid": LILAC}
    names = {"vector": "vector (nomic-embed-text)", "fulltext": "Postgres full-text", "hybrid": "hybrid (rank fusion)"}
    x0, scale, y = 480, 46, 130
    for kind, title, sub in [("paraphrase", "paraphrased", "few words shared with the answer"),
                             ("exact", "names an identifier", "127.0.0.1, MAX_AUC_DROP...")]:
        d.text(70, y + 10, title, "head", HEAD)
        d.text(70, y + 40, sub, "note", MUTED)
        for how in ["vector", "fulltext", "hybrid"]:
            h, n = r[how][kind]
            d.rect(x0, y - 14, n * scale, 34, "#1b2129")
            d.rect(x0, y - 14, h * scale, 34, colors[how])
            d.text(x0 + n * scale + 16, y + 10, f"{h}/{n}", "lbl", colors[how])
            y += 50
        y += 60
    lx = 70
    for how in ["vector", "fulltext", "hybrid"]:
        d.rect(lx, y - 18, 22, 22, colors[how]); d.text(lx + 34, y, names[how], "small", TEXT); lx += 420
    d.text(70, y + 60, "Vectors win on paraphrases. On exact names, plain text search holds its own. Each step is one question.", "note", MUTED)
    d.shot("retrieval")


def thumbnail():
    r = results()
    a = answers()
    unans = [x for x in a if not x["expect"]]
    refused_right = sum(x["answer"]["not_in_docs"] for x in unans)
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 4 · retrieval, with checks", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, "69 chunks of the project's own docs · pgvector + qwen3.5:4b", SKY)
    rows = [(320, "right chunk in the top 3, vector", "%d/%d" % r["vector"]["all"], SKY),
            (410, "right chunk in the top 3, full-text", "%d/%d" % r["fulltext"]["all"], AMBER),
            (500, "refused the questions the docs can't answer", f"{refused_right}/{len(unans)}", MINT)]
    for y, label, val, c in rows:
        d.text(180, y, label, "big", c)
        d.text(1420, y, val, "big", c, "end")
    d.text(180, 620, "re-run ingest: 0 chunks embedded · edit one post: 2", "big", TEXT)
    d.text(180, 750, "label the questions first", "title", HEAD)
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [retrieval, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
