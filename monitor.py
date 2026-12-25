"""Virtual sensor monitor. No hardware. Run: python monitor.py"""
import csv, json, os

def path(name):
    return "inputs/" + name if os.path.exists("inputs/" + name) else name

SENSORS = {"voltage", "current", "temperature"}

def evaluate(row):
    """ALARM if value > threshold, else NORMAL; bad input is rejected, never filled in."""
    for field in ("sample_id", "timestamp", "sensor", "value", "threshold", "status"):
        if str(row.get(field, "")).strip() == "":
            return "REJECTED missing " + field
    if row["sensor"] not in SENSORS:
        return "REJECTED unknown sensor"
    try:
        value, limit = float(row["value"]), float(row["threshold"])
    except ValueError:
        return "REJECTED not a number"
    if not (0 <= value <= 100 and 0 <= limit <= 100):
        return "REJECTED out of range 0-100"
    return "ALARM" if value > limit else "NORMAL"

rows = list(csv.DictReader(open(path("practice-data.csv"), newline="")))
mock = json.load(open(path("mock-input.json")))
same = [{k: str(v) for k, v in m.items()} for m in mock] == rows
results = [evaluate(r) for r in rows]
for r, res in zip(rows, results):
    print(r["sample_id"], r["sensor"], r["value"], r["threshold"], res)
print(f"rows={len(rows)} alarm={results.count('ALARM')} normal={results.count('NORMAL')} "
      f"rejected={sum(x.startswith('REJECTED') for x in results)} json_matches_csv={same}")

print("--- validation (T02 and T03 are synthetic) ---")
base = rows[0]
cases = [("T01", "Normal input", base, "NORMAL"),
         ("T02", "Missing value", {**base, "value": ""}, "REJECTED missing value"),
         ("T03", "Value 150 outside 0-100", {**base, "value": "150"}, "REJECTED out of range 0-100")]
with open("validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    for tid, name, row, expected in cases:
        observed = evaluate(row)
        verdict = "PASS" if observed == expected else "FAIL"
        print(tid, name, "| expected:", expected, "| observed:", observed, "|", verdict)
        w.writerow([tid, name, expected, observed, verdict, "run-log.txt line " + tid])
