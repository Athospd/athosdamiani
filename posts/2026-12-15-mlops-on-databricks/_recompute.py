# Recomputes silver and gold locally with DuckDB from the daily CSVs, following src/ingest.py and src/churn_sql.py,
# and checks the result against numbers queried from Databricks (features_real.json, real_numbers.json).
# The diagrams in _make_diagrams.py read from here, so every value they draw matches the real pipeline.
#   python _recompute.py   (prints the checks; imported by _make_diagrams.py)
import json, pathlib
import duckdb

VID = pathlib.Path("C:/Users/ap_da/Videos/mlops-databricks")
SRC = VID / "source"
# the files uploaded to churn_dev (README: replay.py --until 2011-09-30 --target dev)
FILES = VID / "data" / "upload_2011-09-30"
db = duckdb.connect()

# silver, as in ingest.py: rows with a customer, typed, exact duplicates removed, returns flagged, line amount
db.execute(f"""
CREATE TABLE lines AS
SELECT *, starts_with(invoice, 'C') AS is_return, quantity * price AS amount FROM (
  SELECT DISTINCT "Invoice" AS invoice, "StockCode" AS stock_code, CAST("Quantity" AS INT) AS quantity,
         CAST("InvoiceDate" AS TIMESTAMP) AS invoice_ts, CAST("Price" AS DOUBLE) AS price,
         CAST(CAST("Customer ID" AS DOUBLE) AS INT) AS customer_id, "Country" AS country
  FROM read_csv('{FILES.as_posix()}/invoices_*.csv', all_varchar = true, header = true)
  WHERE "Customer ID" IS NOT NULL)""")

# gold, as in churn_sql.py (Spark's datediff(a, b) = days from b to a)
db.execute("""
CREATE TABLE snapshots AS
SELECT CAST(unnest(generate_series(date_trunc('month', min(invoice_ts)) + INTERVAL 3 MONTH,
                                   date_trunc('month', max(invoice_ts)), INTERVAL 1 MONTH)) AS DATE) AS snapshot_date
FROM lines""")
db.execute("""
CREATE TABLE features AS
SELECT l.customer_id, s.snapshot_date,
  datediff('day', max(CASE WHEN NOT is_return THEN invoice_ts END)::DATE, s.snapshot_date) AS recency_days,
  datediff('day', min(invoice_ts)::DATE, s.snapshot_date) AS tenure_days,
  count(DISTINCT CASE WHEN NOT is_return AND invoice_ts >= s.snapshot_date - INTERVAL 90 DAY THEN invoice END) AS orders_90d,
  count(DISTINCT CASE WHEN NOT is_return THEN invoice END) AS orders_365d,
  coalesce(sum(CASE WHEN NOT is_return THEN amount END), 0) AS spend_365d,
  coalesce(sum(CASE WHEN NOT is_return THEN amount END), 0)
    / greatest(count(DISTINCT CASE WHEN NOT is_return THEN invoice END), 1) AS avg_basket_365d,
  avg(CAST(is_return AS INT)) AS return_line_share_365d
FROM snapshots s JOIN lines l
  ON l.invoice_ts < s.snapshot_date AND l.invoice_ts >= s.snapshot_date - INTERVAL 365 DAY
GROUP BY l.customer_id, s.snapshot_date
HAVING max(CASE WHEN NOT is_return THEN invoice_ts END) IS NOT NULL""")
db.execute("""
CREATE TABLE labels AS
SELECT f.customer_id, f.snapshot_date, CASE WHEN count(l.invoice) = 0 THEN 1 ELSE 0 END AS churn
FROM features f LEFT JOIN lines l
  ON l.customer_id = f.customer_id AND NOT l.is_return
 AND l.invoice_ts >= f.snapshot_date AND l.invoice_ts < f.snapshot_date + INTERVAL 90 DAY
WHERE f.snapshot_date + INTERVAL 90 DAY <= (SELECT max(invoice_ts) FROM lines)
GROUP BY f.customer_id, f.snapshot_date""")


def q(sql):
    return db.execute(sql).fetchall()


# the checks against Databricks
real_f = json.loads((SRC / "features_real.json").read_text())
R = json.loads((SRC / "real_numbers.json").read_text())["training"]
for cid, d, rec, o90, basket, _ret, churn in real_f["rows"]:
    (r_, o_, b_, c_), = q(f"""SELECT recency_days, orders_90d, avg_basket_365d, churn FROM features JOIN labels
                USING (customer_id, snapshot_date) WHERE customer_id = {cid} AND snapshot_date = DATE '{d}'""")
    assert (r_, o_, c_) == (rec, o90, churn) and abs(b_ - basket) <= 0.05 + 1e-9, (d, r_, o_, b_, c_)  # basket was queried rounded to 0.1
MONTHS = [r[0] for r in q("SELECT DISTINCT snapshot_date FROM labels ORDER BY 1")]
VALID_FROM = MONTHS[-3]
n_train = q(f"SELECT count(*) FROM labels WHERE snapshot_date < DATE '{VALID_FROM}'")[0][0]
n_valid = q(f"SELECT count(*) FROM labels WHERE snapshot_date >= DATE '{VALID_FROM}'")[0][0]
(rate,) = q(f"SELECT avg(churn) FROM labels WHERE snapshot_date >= DATE '{VALID_FROM}'")[0]
assert (n_train, n_valid, round(rate, 4)) == (R["n_train"], R["n_valid"], R["valid_churn_rate"]), (n_train, n_valid, rate)

if __name__ == "__main__":
    print("silver lines", q("SELECT count(*) FROM lines")[0][0])
    print("labelled months", MONTHS[0], "to", MONTHS[-1], "| validation from", VALID_FROM)
    print("n_train", n_train, "n_valid", n_valid, "valid churn rate", round(rate, 4), "-> all match Databricks")
