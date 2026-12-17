# Draws the post's images from the real logs in _monitor_log/ (copied from churn-copilot/llm/logs):
# weeks.png (the signals for week 1, week 2 and week 2 after the docs update) and thumbnail.png.
#   python _make_diagrams.py [weeks] [thumbnail]
import re, sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "_monitor_log"


def signals():
    t = (LOG / "monitor-weeks-after.txt").read_text(encoding="utf-8")
    pick = lambda name: re.search(rf"^{re.escape(name)}\s+(\S+)\s+(\S+)\s+(\S+)$", t, re.M).groups()
    refused = [int(x.rstrip("%")) for x in pick("refused (final answer)")]
    dist = [float(x) for x in pick("top-1 distance, median")]
    w2 = int(re.search(r"w2: labelled sample (\d+)/20", (LOG / "monitor-weeks.txt").read_text(encoding="utf-8")).group(1))
    after = int(re.search(r"w2-docs-updated: labelled sample (\d+)/20", t).group(1))
    return refused, dist, w2, after


def weeks():
    refused, dist, w2, after = signals()
    d = Doc(1400, 700)
    d.panel(30, 30, 1340, 640, "what monitoring sees, with no labels: share of answers refused", SKY)
    names = [("week 1", "56 questions like the eval sets", MINT), ("week 2", "33: parts 4-6, 10 old, 3 off-topic", PINK),
             ("week 2, docs updated", "same 33, parts 4-6 ingested", AMBER)]
    x0, sc, y = 520, 7, 170
    for (n, sub, c), r, dd in zip(names, refused, dist):
        d.text(70, y + 4, n, "head", c)
        d.text(70, y + 34, sub, "note", MUTED)
        d.rect(x0, y - 22, r * sc, 44, c)
        d.text(x0 + r * sc + 20, y + 8, f"{r}%", "lbl", c)
        d.text(1330, y + 8, f"top-1 dist {dd:.3f}", "note", MUTED, "end")
        y += 130
    d.text(70, y + 10, f"The labelled sample of week 2 (20 questions on parts 4-6): {w2}/20 right before the update, {after}/20 after", "note", TEXT)
    d.text(70, y + 40, "by the code grader (11/20 by my reading). The refusal rate moved first; distance barely moved.", "note", TEXT)
    d.shot("weeks")


def thumbnail():
    refused, dist, w2, after = signals()
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 7 · monitoring without labels", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, "the docs assistant, two weeks of traffic", SKY)
    rows = [(320, "week 1: refused", f"{refused[0]}%", MINT), (410, "week 2: refused", f"{refused[1]}%", PINK),
            (500, "week 2, docs updated", f"{refused[2]}%", AMBER)]
    for y, label, val, c in rows:
        d.text(180, y, label, "big", c)
        d.text(1420, y, val, "big", c, "end")
    d.text(180, 620, "guardrails caught 4/4 bad answers from part 5", "big", TEXT)
    d.text(180, 750, "watch the refusals", "title", HEAD)
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [weeks, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
