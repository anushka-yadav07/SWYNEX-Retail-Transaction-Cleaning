"""Run three validation cases and record what actually happened."""
import csv, subprocess, sys
from pathlib import Path

root = Path(__file__).parent
t = root / "tests"
head = "order_id,date,region,category,quantity,unit_price,unit_cost,returned\n"
(t / "T02-input.csv").write_text(head)
(t / "T03-input.csv").write_text(head +
    "SYN-1,2026-01-05,North,Home,-2,100,60,0\n"
    "SYN-2,2026-02-30,South,Office,1,100,60,0\n"
    "SYN-3,2026-01-05,East,Office,1,100,60,0\n"
    "SYN-3,2026-01-05,East,Office,4,100,60,0\n")

def run(src, out):
    p = subprocess.run([sys.executable, str(root / "clean.py"), str(src), str(out)], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()

cases = [
    ("T01", "Normal input", root / "data/retail-sales-raw.csv", root / "output",
     "Exit 0; 525 input = 25 duplicates + 17 quarantined + 483 accepted",
     lambda c, o: c == 0 and all(s in o for s in ("input_rows: 525", "duplicates_removed: 25", "quarantined_rows: 17", "accepted_rows: 483", "reconciled: True"))),
    ("T02", "Missing or empty input", t / "T02-input.csv", t / "T02-output",
     "Non-zero exit with 'no data rows' error",
     lambda c, o: c != 0 and "no data rows" in o),
    ("T03", "Constraint violation", t / "T03-input.csv", t / "T03-output",
     "Negative quantity, impossible date and conflicting duplicate ID rows all quarantined; 0 accepted",
     lambda c, o: c == 0 and "quarantined_rows: 4" in o and "accepted_rows: 0" in o),
]
rows = []
for tid, name, src, out, expected, ok in cases:
    code, text = run(src, out)
    log = t / f"{tid}-log.txt"
    log.write_text(f"exit_code: {code}\n{text}\n")
    rows.append([tid, name, expected, f"exit {code}; " + text.replace("\n", "; "),
                 "PASS" if ok(code, text) else "FAIL", f"tests/{log.name}"])
with open(root / "validation-results.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow("test_id,test_case,expected,observed,pass_fail,evidence".split(",")); w.writerows(rows)
for r in rows: print(r[0], r[4], r[3])
