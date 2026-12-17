# Draws the post's images from the real logs in _api_log/ (copied from churn-copilot/llm/logs):
# latency.png (median and p90 per run, with cost per 1,000 answers) and thumbnail.png.
#   python _make_diagrams.py [latency] [thumbnail]
import re, sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "_api_log"


def runs():
    out = []
    for line in (LOG / "eval-backends.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s+(.+?)\s+(gate-\S+)\s+pass (\d+)/25\s+p50 ([\d.]+) s\s+p90 ([\d.]+) s.*\(([\d.]+) per 1,000 answers\)", line)
        if m:
            name, tag, p, p50, p90, k = m.groups()
            out.append(dict(name=name, tag=tag, passed=int(p), p50=float(p50), p90=float(p90), per1k=float(k)))
    assert len(out) == 8, out
    return out


def gpu():
    t = (LOG / "eval-backends.txt").read_text(encoding="utf-8")
    m = re.search(r"mean ([\d.]+) W.*max (\d+) C, SM clock median (\d+) MHz \(max (\d+)\); ([\d.]+) Wh for 25 answers = (\d+) Wh per 1,000", t)
    return dict(zip(["w", "c", "clk", "clkmax", "wh", "wh1k"], m.groups()))


COL = {"laptop qwen3.5:4b": LILAC, "claude-haiku-5-5": MINT, "claude-sonnet-5-5": SKY}
SHORT = {"laptop qwen3.5:4b": "laptop GPU", "claude-haiku-5-5": "Haiku 5.5", "claude-sonnet-5-5": "Sonnet 5.5"}


def latency():
    rs = runs()
    d = Doc(1400, 900)
    d.panel(30, 30, 1340, 840, "same 25 questions: seconds per answer, median (block) and p90 (line)", SKY)
    x0, sc, y = 330, 95, 150
    for s in range(0, 8):
        x = x0 + s * sc
        d.rect(x, 110, 1, 610, "#2a3038")
        d.text(x, 100, f"{s} s", "note", MUTED, "middle")
    for r in rs:
        c = COL[r["name"]]
        d.text(70, y + 6, SHORT[r["name"]], "lbl", c)
        d.text(70, y + 32, r["tag"], "note", MUTED)
        d.rect(x0, y - 2, int(r["p90"] * sc), 4, c)
        d.rect(x0, y - 14, int(r["p50"] * sc), 28, c)
        cost = "no API bill" if r["per1k"] == 0 else f"${r['per1k']:.2f} / 1,000"
        d.text(1330, y + 8, f"{r['passed']}/25 · {cost}", "lbl", c, "end")
        y += 74
    g = gpu()
    d.text(70, y + 20, f"Laptop GPU in run d: {g['w']} W mean, up to {g['c']} C, clock median {g['clk']} of {g['clkmax']} MHz: {g['wh1k']} Wh per 1,000 answers.", "note", MUTED)
    d.text(70, y + 48, "API times include the network from my laptop. Laptop runs a-b were during part 5, c-d today: same code, same verdicts.", "note", MUTED)
    d.shot("latency")


def thumbnail():
    rs = runs()
    best = lambda n: min(r for r in rs if r["name"] == n)
    by = {n: [r for r in rs if r["name"] == n] for n in COL}
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 6 · API or GPU", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, "25 held-out questions, three backends", SKY)
    y = 320
    for n, rows in by.items():
        lo, hi = min(r["p50"] for r in rows), max(r["p50"] for r in rows)
        cost = "no API bill" if rows[0]["per1k"] == 0 else f"${rows[0]['per1k']:.2f} / 1k"
        d.text(180, y, SHORT[n], "big", COL[n])
        d.text(700, y, f"{rows[0]['passed']}/25", "big", COL[n])
        d.text(900, y, f"{lo:.1f}-{hi:.1f} s", "big", COL[n])
        d.text(1420, y, cost, "big", COL[n], "end")
        y += 90
    d.text(180, 620, "the laptop: same verdicts, 2.7x apart in speed", "big", TEXT)
    d.text(180, 750, "measure, then decide", "title", HEAD)
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [latency, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
