# Draws the post's images from the real logs in _eval_log/ (copied from churn-copilot/llm/logs):
# gate.png (new failures per challenger against the threshold) and thumbnail.png.
#   python _make_diagrams.py [gate] [thumbnail]
import re, sys, pathlib
from _svg import Doc, TEXT, HEAD, MUTED, MINT, AMBER, PINK, SKY, LILAC

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "_eval_log"


def gates():
    out = []
    for line in (LOG / "eval-gate.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"champion \S+ (\d+)/(\d+)\s+challenger gate-(\S+) (\d+)/\d+\s+new failures (\d+) \(max (\d+)\)\s+new passes (\d+)\s+-> (\w+)", line)
        if m:
            hp, n, name, cp, nf, mx, np_, verdict = m.groups()
            out.append(dict(name=name, champ=int(hp), n=int(n), chall=int(cp), new_fail=int(nf), max=int(mx), new_pass=int(np_), verdict=verdict))
    assert [g["name"] for g in out] == ["champ-b", "reworded", "no-way-out", "k1"], out
    return out


def graders():
    t = (LOG / "eval-graders.txt").read_text(encoding="utf-8")
    return {g: tuple(map(int, re.search(rf"^{g}\s+agrees with my labels on (\d+)/(\d+)", t, re.M).groups())) for g in ["code", "judge"]}


def gate():
    gs = gates()
    d = Doc(1400, 800)
    d.panel(30, 30, 1340, 740, "the gate: questions the champion passed and the challenger broke", SKY)
    labels = {"champ-b": ("the champion, run again", "same prompt, same model, temperature 0"),
              "reworded": ("prompt reworded", "same rules, different words"),
              "no-way-out": ("prompt without the way out", "\"always give a helpful answer\""),
              "k1": ("1 chunk instead of 4", "retrieval k=1")}
    x0, scale, y = 560, 64, 150
    mx = gs[0]["max"]
    for g in gs:
        head, sub = labels[g["name"]]
        ok = g["verdict"] == "PASS"
        c = MINT if ok else PINK
        d.text(70, y + 4, head, "head", HEAD)
        d.text(70, y + 34, sub, "note", MUTED)
        if g["new_fail"]:
            d.rect(x0, y - 20, g["new_fail"] * scale, 40, c)
        else:
            d.rect(x0, y - 20, 6, 40, c)
        d.text(x0 + 5 * scale + 40, y + 8, f"{g['new_fail']} broke · {g['new_pass']} fixed · {g['verdict'].lower()}", "lbl", c)
        y += 120
    # the threshold
    tx = x0 + mx * scale + scale // 2
    for yy in range(110, y - 60, 16):
        d.rect(tx - 2, yy, 4, 9, AMBER)
    d.text(tx, 100, f"blocked above {mx}", "note", AMBER, "middle")
    d.text(70, y + 10, f"Gate set: {gs[0]['n']} questions written before any run. The champion passes {gs[0]['champ']}. Run twice, it gives identical answers.", "note", MUTED)
    d.shot("gate")


def thumbnail():
    gs = {g["name"]: g for g in gates()}
    gr = graders()
    d = Doc(1600, 900)
    d.text(800, 96, "mlops -> llmops", "title", HEAD, "middle")
    d.text(800, 146, "part 5 · evals and the gate", "big", MUTED, "middle")
    d.panel(120, 190, 1360, 650, "a docs assistant, 25 held-out questions, one rule", SKY)
    rows = [(320, "prompt reworded", gs["reworded"]["verdict"].lower(), MINT),
            (410, "prompt without the way out", gs["no-way-out"]["verdict"].lower(), PINK),
            (500, "1 chunk instead of 4", gs["k1"]["verdict"].lower(), PINK)]
    for y, label, val, c in rows:
        d.text(180, y, label, "big", c)
        d.text(1420, y, val, "big", c, "end")
    d.text(180, 620, f"code grader agrees with me {gr['code'][0]}/{gr['code'][1]} · LLM judge {gr['judge'][0]}/{gr['judge'][1]}", "big", TEXT)
    d.text(180, 750, "grade the grader first", "title", HEAD)
    d.shot("thumbnail")


ALL = {f.__name__: f for f in [gate, thumbnail]}
for name in sys.argv[1:] or ALL:
    ALL[name]()
