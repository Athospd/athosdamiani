# Builds the two diagrams of what src/ingest.py does, as crops of one drawing: _ingest_bronze.html (Auto Loader
# into bronze) and _ingest_silver.html (one real line of invoices_2011-12-09.csv followed column by column into silver).
# Regenerate:
#   1. python _make_ingest.py   (needs the daily CSVs written by the repo's scripts/replay.py, at DAILY;
#      prints each part's height)
#   2. for each part: chrome --headless=new --hide-scrollbars --window-size=1400,<height> --virtual-time-budget=6000 \
#        --screenshot=<absolute path>/ingest_<part>.png file:///<absolute path>/_ingest_<part>.html
import csv, html, pathlib

here = pathlib.Path(__file__).parent
DAILY = pathlib.Path("C:/Users/ap_da/Videos/mlops-databricks/data/daily")
W, H = 1400, 1330
BG, PANEL, BAR = "#0b0d10", "#12161b", "#10141a"
TEXT, HEAD, MUTED = "#cfd5dc", "#eef1f4", "#7c8692"
MINT, AMBER, PINK, SKY, LILAC = "#6ee7a0", "#f2b84b", "#ff7eb6", "#6cc4ff", "#b69cff"

# The real line, read from the file the way Auto Loader reads a CSV: every value as text.
FILE = "invoices_2011-12-09.csv"
with open(DAILY / FILE, newline="", encoding="utf-8") as f:
    row = next(r for r in csv.DictReader(f) if r["Invoice"] == "C581490")
assert (row["Quantity"], row["Price"], row["Customer ID"]) == ("-12", "1.95", "14397.0")
qty, price = int(row["Quantity"]), float(row["Price"])
amount = qty * price
assert round(amount, 2) == -23.4
out = []


def rect(x, y, w, h, c, extra=""):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')


def text(x, y, s, cls, fill=TEXT, anchor="start"):
    out.append(f'<text x="{x}" y="{y}" class="{cls}" fill="{fill}" text-anchor="{anchor}">{html.escape(s)}</text>')


def panel(x, y, w, h, label, accent):
    rect(x + 10, y + 10, w, h, "#000", 'opacity=".55"')
    rect(x - 4, y - 4, w + 8, h + 8, accent)
    rect(x, y, w, h, PANEL)
    rect(x, y, w, 50, BAR)
    for i, c in enumerate([PINK, AMBER, MINT]):
        rect(x + 20 + i * 24, y + 19, 12, 12, c)
    text(x + 104, y + 34, label, "lbl", accent)


def box(x, y, w, h, accent):
    rect(x - 2, y - 2, w + 4, h + 4, accent)
    rect(x, y, w, h, BAR)


def arrow(x1, x2, y, c=MUTED):
    rect(x1, y - 2, x2 - x1 - 12, 4, c)
    out.append(f'<polygon points="{x2 - 14},{y - 10} {x2},{y} {x2 - 14},{y + 10}" fill="{c}"/>')


rect(0, 0, W, H, BG)
out.append('<pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse">'
           '<rect width="2" height="2" fill="rgba(255,255,255,.05)"/></pattern>')
rect(0, 0, W, H, "url(#d)")

# 1. bronze
panel(40, 150, 1320, 330, "bronze: Auto Loader reads only the new files", SKY)
text(70, 238, "landing volume", "small", MUTED)
for i, (day, new) in enumerate([("07", False), ("08", False), ("09", True)]):
    y = 256 + i * 58
    box(70, y, 370, 44, AMBER if new else "#2a313a")
    text(86, y + 30, f"{'▸' if new else '✓'} invoices_2011-12-{day}.csv", "small", AMBER if new else MUTED)
text(70, 452, "✓ already in the checkpoint", "note", MUTED)
arrow(452, 506, 342)
box(516, 230, 352, 214, SKY)
text(536, 270, "Auto Loader", "head", SKY)
for i, s in enumerate(["checkpoint: skips files", "it has already read", "", "availableNow: reads the", "new ones, then stops"]):
    text(536, 310 + i * 30, s, "small")
arrow(880, 934, 342)
box(944, 230, 386, 214, MINT)
text(964, 270, "bronze.invoices", "head", MINT)
for i, s in enumerate(["the 8 CSV columns, renamed", "to snake_case, all as text", "", "+ _file: the source file", "+ _ingested_at: load time"]):
    text(964, 310 + i * 30, s, "small")

# 2. silver, one real line
panel(40, 540, 1320, 750, f"silver: one real line of {FILE}", AMBER)
X1, X2, X3, X4, X5 = 80, 260, 700, 880, 1150
text(X1, 630, "bronze.invoices", "colh", MUTED)
text(X3, 630, "silver.invoice_lines", "colh", MUTED)
rect(X1, 646, 1240, 2, "#2a313a")
ts = row["InvoiceDate"]
rows = [  # (bronze column, bronze value, silver column, silver value, note)
    ("invoice", row["Invoice"], "invoice", row["Invoice"], ""),
    ("stock_code", row["StockCode"], "stock_code", row["StockCode"], ""),
    ("description", "VICTORIAN GLASS HANG…", None, None, ""),
    ("quantity", row["Quantity"], "quantity", str(qty), "int"),
    ("invoice_date", ts, "invoice_ts", ts, "timestamp"),
    ("price", row["Price"], "price", str(price), "double"),
    ("customer_id", row["Customer ID"], "customer_id", str(int(float(row["Customer ID"]))), "int"),
    ("country", row["Country"], "country", row["Country"], ""),
    ("_file", f"…/{FILE}", None, None, ""),
    ("_ingested_at", "(time of the run)", None, None, ""),
    (None, None, "is_return", "true", "starts with C"),
    (None, None, "amount", f"{amount:.1f}", "quantity × price"),
]
assert row["Description"].startswith("VICTORIAN GLASS HANG")
for i, (bc, bv, sc, sv, note) in enumerate(rows):
    y = 690 + i * 40
    if bc:
        text(X1, y, bc, "small", MUTED)
        text(X2, y, bv if bv.startswith(("…", "(")) else f'"{bv}"', "small", AMBER)
    if sc:
        if bc:
            arrow(X2 + 360, X3 - 16, y - 7, "#3a434e")
        text(X3, y, sc, "small", LILAC if not bc else MUTED)
        text(X4, y, sv, "small", LILAC if not bc else MINT)
        text(X5, y, note, "note", MUTED)
    else:
        text(X3, y, "not kept", "small", PINK)
rect(X1, 1166, 1240, 2, "#2a313a")
for i, s in enumerate(["Before this, rows with no customer_id are dropped. After it, exact duplicate lines are",
                       "dropped. The table is rebuilt from all of bronze on every run; gold comes next, in features.py."]):
    text(X1, 1208 + i * 34, s, "small")

for part, (y0, h) in {"bronze": (116, 400), "silver": (506, 814)}.items():  # the two crops
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 {y0} {W} {h}" '
           f'shape-rendering="crispEdges">{"".join(out)}</svg>')
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Silkscreen&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{BG}}} svg{{display:block}}
.title{{font:44px Silkscreen,monospace}} .sub{{font:500 22px 'IBM Plex Mono',monospace}}
.lbl{{font:600 24px 'IBM Plex Mono',monospace}} .head{{font:600 26px 'IBM Plex Mono',monospace}}
.colh{{font:600 20px 'IBM Plex Mono',monospace}} .small{{font:500 22px 'IBM Plex Mono',monospace}}
.note{{font:500 19px 'IBM Plex Mono',monospace}}</style>
</head><body>{svg}</body></html>"""
    (here / f"_ingest_{part}.html").write_text(page, encoding="utf-8")
    print(part, h)
