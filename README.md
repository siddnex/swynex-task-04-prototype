# Sensor Monitor Prototype Documentation (SWYNEX Task 04)

Synthetic, offline prototype documentation for a simulated sensor monitoring workflow using `practice-data.csv` and `mock-input.json`. All data is fictional practice input with no physical hardware, live sensors, or production deployment.

## Original-to-Output Workflow
1. **Inputs:** `practice-data.csv` (24 rows), `mock-input.json` (24 records), `data-dictionary.csv` (schema reference), and `validation-template.csv`.
2. **Processing:** `test_sensor_logic.py` (Python standard library only: `csv`, `json`, `math`, `pathlib`) performs single-pass schema/guard checks, CSV-vs-JSON parity verification, and edge-case tests (`T01`–`T05`).
3. **Outputs:** `test_results.txt` (full execution log), `validation_results.csv` (populated evidence table), and this `README.md`.

## Virtual Wiring (Logical Signal Map)
- **Virtual `voltage` channel:** Maps `sample_id`, `timestamp`, `value`, `threshold`, and `status` to software comparator logic (`value > threshold` -> `ALERT`, `value <= threshold` -> `NOMINAL`).
- **Virtual `current` channel:** Uses the same single-pass parser and comparator rules with no shunt resistor or ADC scaling.
- **Virtual `temperature` channel:** Evaluates against per-row thresholds with no thermal probe or calibration drift model.
- **Guard rail:** Traps invalid `status` values, blank/missing inputs, non-finite values (`NaN`), and negative constraints as `FAULT`.

## Setup & Reproduction
Requires Python 3.10+ (no external packages):

```bash
python test_sensor_logic.py