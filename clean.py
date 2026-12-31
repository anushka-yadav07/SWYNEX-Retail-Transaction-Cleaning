"""Clean the synthetic retail sales file. Standard library only."""
import argparse, csv, sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = "order_id date region category quantity unit_price unit_cost returned".split()

def number(text):
    try:
        value = Decimal(text)
        return value if value.is_finite() else None
    except InvalidOperation:
        return None

def problems(r):
    out = []
    if not r["order_id"]: out.append("missing order_id")
    try:
        if datetime.strptime(r["date"], "%Y-%m-%d").strftime("%Y-%m-%d") != r["date"]:
            out.append("invalid date")
    except ValueError:
        out.append("invalid date")
    for f in ("region", "category"):
        if not r[f]: out.append("missing " + f)
    q = number(r["quantity"])
    if q is None or q <= 0 or q != int(q): out.append("quantity must be a positive whole number")
    for f in ("unit_price", "unit_cost"):
        if not r[f]: out.append("missing " + f)
        elif number(r[f]) is None or number(r[f]) <= 0: out.append(f + " must be a positive number")
    if r["returned"] not in ("0", "1"): out.append("returned must be 0 or 1")
    return out

def write(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("outdir")
    a = ap.parse_args()
    try:
        with open(a.input, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames != FIELDS:
                sys.exit(f"ERROR: expected columns {FIELDS}, got {reader.fieldnames}")
            raw = list(reader)
    except FileNotFoundError:
        sys.exit(f"ERROR: input file not found: {a.input}")
    if not raw:
        sys.exit("ERROR: input file has no data rows")

    log, unique, seen = [], [], {}
    def note(line, oid, action, detail):
        log.append(dict(source_line=line, order_id=oid, action=action, detail=detail))

    for line, row in enumerate(raw, start=2):
        if None in row or None in row.values():
            sys.exit(f"ERROR: line {line} has the wrong number of fields")
        key = tuple(row[f] for f in FIELDS)
        if key in seen:
            note(line, row["order_id"], "removed_duplicate", f"exact copy of line {seen[key]}")
            continue
        seen[key] = line
        clean = {f: row[f].strip() for f in FIELDS}
        clean["category"] = clean["category"].title()
        for f in FIELDS:
            if clean[f] != row[f]:
                note(line, clean["order_id"], "standardised", f"{f}: {row[f]!r} -> {clean[f]!r}")
        unique.append((line, clean))

    # Same ID with different values cannot be resolved safely.
    ids = defaultdict(int)
    for _, r in unique: ids[r["order_id"]] += 1
    good, bad = [], []
    for line, r in unique:
        reasons = problems(r)
        if ids[r["order_id"]] > 1: reasons.append("order_id repeated (check the other rows)")
        if reasons:
            bad.append(dict(r, source_line=line, reason="; ".join(reasons)))
            note(line, r["order_id"], "quarantined", "; ".join(reasons))
        else:
            good.append(r)

    dups = len(raw) - len(unique)
    revenue = sum((Decimal(r["quantity"]) * Decimal(r["unit_price"]) for r in good if r["returned"] == "0"), Decimal(0))
    reasons = Counter(x for b in bad for x in b["reason"].split("; "))
    summary = [f"input_rows: {len(raw)}", f"duplicates_removed: {dups}",
               f"quarantined_rows: {len(bad)}", f"accepted_rows: {len(good)}",
               f"reconciled: {len(raw) == dups + len(bad) + len(good)}",
               f"accepted_returned_rows: {sum(r['returned'] == '1' for r in good)}",
               f"gross_revenue_non_returned: {revenue}"]
    summary += [f"reason[{k}]: {v}" for k, v in sorted(reasons.items())]

    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    write(out / "retail-sales-clean.csv", FIELDS, good)
    write(out / "quarantine.csv", ["source_line"] + FIELDS + ["reason"], bad)
    write(out / "quality-log.csv", ["source_line", "order_id", "action", "detail"], log)
    (out / "summary.txt").write_text("\n".join(summary) + "\n")
    print("\n".join(summary))

if __name__ == "__main__":
    main()
