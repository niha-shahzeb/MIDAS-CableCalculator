# Cable Size Calculator — Streamlit

Web port of `Cable_Size_Calculator_-_Updated.xlsx`. Output is verified
cell-for-cell against the workbook (138/138 formula cells match).

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Layout

```
app.py                    Streamlit UI
engine.py                 Calculation engine (Excel MATCH/INDEX/CHOOSE/LOOKUP)
cable_config.py           Row-by-row transcription of every formula range
FORMULAS_PSEUDOCODE.md    Pseudocode spec of all Excel formulas
verify.py                 Re-runs the check against the original workbook
data/*.csv                All 19 sheets exported, plus voltage_drop.csv
```

## Verify against Excel

```bash
python verify.py     # needs the original .xlsx path in the script
```

## Note on fidelity

The workbook contains several formula defects (rows whose O/P/Q cells point at
the wrong cells and return `#N/A`, a `IF(6="Multi Core")` typo, mismatched row
ranges between columns). These are reproduced exactly rather than corrected,
per the requirement that nothing be changed or tweaked. All are catalogued in
section 8 of `FORMULAS_PSEUDOCODE.md`.
