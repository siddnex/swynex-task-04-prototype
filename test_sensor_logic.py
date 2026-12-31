import csv
import json
import math
from pathlib import Path

VALID_STATUSES = {"open", "pending", "closed"}


def evaluate_reading(value, threshold, status):
    if status not in VALID_STATUSES:
        return "FAULT", f"invalid status '{status}'"

    if value is None or threshold is None or str(value).strip() == "" or str(threshold).strip() == "":
        return "FAULT", "missing or empty value or threshold"

    try:
        val = float(value)
        thresh = float(threshold)
    except (TypeError, ValueError):
        return "FAULT", f"non-numeric value '{value}' or threshold '{threshold}'"

    if not math.isfinite(val):
        return "FAULT", f"non-finite value '{value}'"
    if not math.isfinite(thresh):
        return "FAULT", f"non-finite threshold '{threshold}'"
    if val < 0:
        return "FAULT", f"out-of-range negative value {val}"

    if val > thresh:
        return "ALERT", f"{val} > {thresh}"
    return "NOMINAL", f"{val} <= {thresh}"


def load_csv_rows(path):
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_json_rows(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_dataset(label, rows, log):
    counts = {"NOMINAL": 0, "ALERT": 0, "FAULT": 0}
    log.append(f"--- {label} ({len(rows)} rows) ---")

    for row in rows:
        sample_id = str(row.get("sample_id", "UNKNOWN"))
        sensor = str(row.get("sensor", "unknown"))
        state, reason = evaluate_reading(row.get("value"), row.get("threshold"), row.get("status"))
        counts[state] += 1
        log.append(f"{sample_id} | {sensor} | {state} | {reason}")

    log.append(
        f"Summary ({label}): NOMINAL={counts['NOMINAL']}, ALERT={counts['ALERT']}, FAULT={counts['FAULT']}"
    )
    log.append("")


def run_validation_cases(log):
    cases = [
        ("T01", "Normal input", 42, 60, "open", "NOMINAL", "SAMPLE-0001: 42 <= 60 (status=open)"),
        ("T02", "Missing or empty input", "", 56, "open", "FAULT", "Synthetic blank value rejected as FAULT"),
        ("T03", "Constraint violation", -5, 60, "open", "FAULT", "Synthetic negative value -5 rejected as FAULT"),
        ("T04", "Out-of-range high value", 92, 52, "open", "ALERT", "SAMPLE-0021: 92 > 52 (status=open)"),
        ("T05", "Non-finite sample", "NaN", 56, "pending", "FAULT", "Synthetic NaN rejected as FAULT"),
    ]

    records = []
    passed = 0

    for test_id, name, val, thresh, status, expected, evidence in cases:
        observed, reason = evaluate_reading(val, thresh, status)
        result = "PASS" if observed == expected else "FAIL"
        if result == "PASS":
            passed += 1

        log.append(
            f"{test_id} | {result} | {name} | expected={expected} | observed={observed} | {reason}"
        )
        records.append({
            "test_id": test_id,
            "test_case": name,
            "expected": expected,
            "observed": observed,
            "pass_fail": result,
            "evidence": evidence,
        })

    log.append(f"Passed: {passed}/{len(cases)}")
    return records


def main():
    base_dir = Path(__file__).resolve().parent
    csv_rows = load_csv_rows(base_dir / "practice-data.csv")
    json_rows = load_json_rows(base_dir / "mock-input.json")

    log = ["SWYNEX Task 04 - Prototype Validation Log", ""]
    check_dataset("practice-data.csv", csv_rows, log)
    check_dataset("mock-input.json", json_rows, log)

    csv_norm = [{k: str(v) for k, v in row.items()} for row in csv_rows]
    json_norm = [{k: str(v) for k, v in row.items()} for row in json_rows]
    parity_ok = csv_norm == json_norm
    log.append(f"CSV vs JSON parity: {'PASS' if parity_ok else 'FAIL'}")
    log.append("")

    validation_rows = run_validation_cases(log)

    report = "\n".join(log) + "\n"
    (base_dir / "test_results.txt").write_text(report, encoding="utf-8")

    with (base_dir / "validation_results.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"],
        )
        writer.writeheader()
        writer.writerows(validation_rows)

    print(report, end="")


if __name__ == "__main__":
    main()