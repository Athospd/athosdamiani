# Draws the post's images from the real run logs in _llm_log/ (copied from churn-copilot/llm/logs):
# latency.png (where one explanation's time goes) and thumbnail.png.
#   python _make_diagrams.py [latency] [thumbnail]
import re, sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "_llm_log"


def calls(name):
    """Per-call lines of a log: dicts of the key=value fields."""
    rows = []
    for line in (LOG / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        if re.match(r"\s*\d+\s+\d+ p=", line):
            f = dict(re.findall(r"(\w+)=([^\s]+)", line))
            f["mhz"] = int(re.search(r"(\d+)MHz", line).group(1))
            rows.append(f)
    return rows


def summary(name, key):
    m = re.search(rf"^{key}\s+p50 ([\d.]+)\s+p95 ([\d.]+)\s+max ([\d.]+)", (LOG / f"{name}.txt").read_text(encoding="utf-8"), re.M)
    return [float(x) for x in m.groups()]


def sec(v):
    return float(v.rstrip("s"))


def latency():
    cold = calls("cold")
    c1, c2 = cold[0], cold[1]
    p50_prompt, p50_gen = summary("schema", "prompt_s")[0], summary("schema", "gen_s")[0]
    p50_total, _, max_total = summary("schema", "total_s")
    think = calls("think")
    think_s = sorted(sec(r["total"]) for r in think)[len(think) // 2]
    assert all(r["ok"] == "False" for r in think)

    d = Doc(1400, 860)
    d.panel(30, 30, 1340, 800, "where one explanation's time goes · qwen3.5:4b, RTX 3070 Laptop", SKY)
    x0, scale = 400, 24  # px per second
    rows = [
        ("first call", "model not loaded yet",
         [(sec(c1["load"]), LILAC), (sec(c1["ttft"]) - sec(c1["load"]), SKY), (sec(c1["total"]) - sec(c1["ttft"]), AMBER)],
         f'{sec(c1["total"]):.1f} s, {sec(c1["load"]):.1f} s of it loading'),
        ("second call", f'GPU still cool, {c2["mhz"]} MHz',
         [(sec(c2["ttft"]), SKY), (sec(c2["total"]) - sec(c2["ttft"]), AMBER)], f'{sec(c2["total"]):.1f} s'),
        ("median call", "GPU at 90 °C, ~220 MHz", [(p50_prompt, SKY), (p50_gen, AMBER)], f"{p50_total:.1f} s"),
        ("longest answer", "531 tokens instead of 236", [(max_total, AMBER)], f"{max_total:.1f} s"),
    ]
    y = 130
    for title, sub, parts, label in rows:
        d.text(70, y + 22, title, "head", HEAD)
        d.text(70, y + 50, sub, "note", MUTED)
        x = x0
        for s, c in parts:
            w = max(3, round(s * scale))
            d.rect(x, y, w, 44, c)
            x += w
        d.text(x + 16, y + 30, label, "small", TEXT)
        y += 100
    # thinking: off the scale
    d.text(70, y + 22, "thinking on", "head", HEAD)
    d.text(70, y + 50, "4,096 tokens, all thinking", "note", MUTED)
    d.rect(x0, y, 900, 44, PINK)
    for i in range(3):
        d.rect(x0 + 600 + i * 14, y - 4, 6, 52, "#12161b")  # the bar is cut: at this scale it would be 6,000 px
    d.text(x0 + 16, y + 30, f"{think_s:.0f} s, no answer", "small", "#0b0d10")
    y += 100
    for i, (lab, c) in enumerate([("loading the model", LILAC), ("reading the prompt", SKY),
                                  ("writing the answer", AMBER), ("thinking", PINK)]):
        d.rect(70 + i * 300, y, 22, 22, c)
        d.text(104 + i * 300, y + 19, lab, "small", TEXT)
    y += 70
    heat = " -> ".join(f'{r["mhz"]}' for r in cold)
    d.text(70, y, f"GPU clock over the first five calls, MHz: {heat}", "small", AMBER)
    d.text(70, y + 34, "Writing speed follows the clock. Loaded, the first word comes within 1.3 s; the answer's length decides the rest.", "note", MUTED)
    d.shot("latency")


def thumbnail():
    txt = (LOG / "schema.txt").read_text(encoding="utf-8")
    m = re.search(r"valid JSON (\d+)/(\d+); with a number not in the input \d+; with a wrong direction (\d+)", txt)
    valid, n, wrong = m.groups()
    think = calls("think")
    assert all(r["ok"] == "False" for r in think)
    p50_ttft, p50_total = summary("schema", "ttft_s")[0], summary("schema", "total_s")[0]
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 3 · one llm call, measured", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, f"{n} churn explanations · qwen3.5:4b on a laptop GPU", SKY)
    for y, label, val, c in [(320, "valid JSON", f"{valid}/{n}", MINT),
                             (410, "a reason pointing the wrong way", f"{wrong}/{n}", PINK),
                             (500, "thinking on: answered", f"0/{len(think)}", AMBER)]:
        d.text(180, y, label, "big", c)
        d.text(1420, y, val, "big", c, "end")
    d.text(180, 620, f"first word {p50_ttft:.1f} s · whole answer {p50_total:.1f} s (median)", "big", TEXT)
    d.text(180, 750, "valid is not the same as right", "title", HEAD)
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [latency, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
