# Cable Size Calculator — Formula Specification (transcribed from Excel)

All logic below is a literal transcription of the `Calculator` sheet. Cell
references in brackets are the originals.

---

## 1. Inputs (Calculator row 7)

| Cell | Field | Type |
|---|---|---|
| B7 | Equipment Rating (KW) | number |
| C7 | Phase Type | `Single Phase` \| `Three Phase` |
| F7 | Cable Cores | `Single Core` \| `Multi Core` |
| G7 | Ambient Temp. Range | 9 bands, `26(°C)-30(°C)` … `66(°C)-70(°C)` |
| I7 | Reference Method | `Refrence Method B/C/D/E/F/G` |
| L7 | Sub Reference Selection | 8 install types (see §6) |
| M7 | Cable Length (m) | number |

Note: the sheet spells it "Refrence" (sic). Strings are matched literally,
so the spelling is preserved everywhere.

---

## 2. Equipment Load — Amps  [D7]

```
IF Phase Type = "Single Phase":
    D = KW * 1000 / 220
ELSE IF Phase Type = "Three Phase":
    D = KW * 1000 / (1.732 * 400 * 0.8)
ELSE:
    D = ""
```
Constants hardcoded in the sheet: 220 V single phase; 400 V, √3≈1.732,
power factor 0.8 three phase.

---

## 3. Required Amps with 25% safety margin  [E7]

```
E = D * 1.25
```

---

## 4. Temperature Correction  [H7]

`IFS` over the ambient band; E7 is DIVIDED by the correction factor.

```
H = E / factor(G)

factor:
    26-30 -> 1.13
    31-35 -> 1.07
    36-40 -> 1.00
    41-45 -> 0.93
    46-50 -> 0.85
    51-55 -> 0.76
    56-60 -> 0.65
    61-65 -> 0.53
    66-70 -> 0.38
```

---

## 5. Cable option columns J, K, N and size columns O, P, Q

Rows 7..22 each correspond to one cable construction (see §7 table).
Every row applies a core-type gate first:

```
IF row is a 3-core (multicore) construction AND Cores = "Single Core":  -> "No Data"
IF row is a 1-core construction          AND Cores = "Multi Core":      -> "No Data"
```

### 5a. Columns J, K, O, P — NEAREST match

Used by J (lookup value = D, equipment load), K (= E, load +25%),
O (= D) and P (= E).

```
col_index  = MATCH(ref_method, <row's method list>, 0)      // exact, else #N/A
lookup_arr = CHOOSE(col_index, <row's column ranges>)       // numeric ampacity column
diff       = ABS(lookup_arr - lookup_value)                 // elementwise
min_diff   = MIN(diff)
match_row  = MATCH(min_diff, diff, 0)                       // FIRST minimum
amp_value  = INDEX(lookup_arr, match_row)

J / K -> amp_value & "A: " & <cable name>
O / P -> amp_value & "A: " & INDEX(<size column B>, match_row) & " mm²"
```

Nearest-match, not next-size-up. It can return an ampacity BELOW the
required current. This is the sheet's behaviour and is preserved.

### 5b. Columns N and Q — NEXT SIZE UP

Used by N and Q; lookup value = H (temperature-corrected amps).
These rows key on `ref_method & "|" & install_type` where a combined key
list exists, otherwise on ref_method alone.

```
key            = ref_method & "|" & install_type      (combined-key rows)
col_index      = MATCH(key, <row's key list>, 0)
lookup_arr     = CHOOSE(col_index, <row's column ranges>)
greater_values = [v for v in lookup_arr if v > lookup_value]
min_value      = MIN(greater_values)                  // smallest ampacity that exceeds
match_row      = MATCH(min_value, lookup_arr, 0)
amp_value      = INDEX(lookup_arr, match_row)

N -> amp_value & "A: " & <cable name>
Q -> INDEX(<size column B>, match_row)                // bare number, e.g. 50
```

Some rows (12,14,15,16,18,19,20,22) use the §5a nearest-match form for
N/Q instead — reproduced per-row exactly as written.

---

## 6. Voltage drop  [R, S, T]

```
R (mV/A/m) = IFERROR(LOOKUP(Q, R28:R44, S28:S44), 0)
S (V)      = M7 * H7 * R / 1000
T (V)      = 400 - S
```

`LOOKUP` here is the approximate-match vector form: it returns the value
for the largest size ≤ Q. It requires the size column to be ascending
(it is). If Q is text ("No Data") or below 1.5, `IFERROR` yields 0.

Note the sheet uses H7 (temperature-corrected amps) as the current in the
drop, and a fixed 400 V base for T, on every row including single-phase.

Voltage-drop table (Calculator R28:S44), mV per amp per metre:

| mm² | mV/A/m | mm² | mV/A/m |
|---|---|---|---|
| 1.5 | 20.341 | 50 | 0.715 |
| 2.5 | 13.197 | 70 | 0.520 |
| 4 | 7.731 | 95 | 0.394 |
| 6 | 5.191 | 120 | 0.337 |
| 10 | 3.094 | 150 | 0.282 |
| 16 | 1.982 | 185 | 0.241 |
| 25 | 1.276 | 240 | 0.201 |
| 35 | 0.955 | 300 | 0.177 |
| | | 400 | 0.155 |

---

## 7. Row → cable construction map

| Row | Construction | Cores gate | Methods (J/K/O/P) |
|---|---|---|---|
| 7 | 3C-PVC-Cu | Multi | B, C, E |
| 8 | 3C-XLPE-Cu | Multi | B, C, E |
| 9 | 3C-PVC-Al | Multi | B, C, E |
| 10 | 3C-XLPE-Al | Multi | B, C, E |
| 11 | 3C-XLPE-CU (Al arm) | Multi | C, E, D |
| 12 | 1C-PVC-CU (Al arm) | Single | C, F |
| 13 | 3C-PVC-CU (arm) | Multi | C, E, D |
| 14 | 1C-PVC-AL | Single | B, C, F |
| 15 | 1C-PVC-AL arm | Single | C, F |
| 16 | 1C-PVC-CU | Single | B, C, F |
| 17 | 3C-PVC-AL arm | Multi | C, E, D |
| 18 | 1C-XLPE-CU (Al arm) | Single | C, F |
| 19 | 1C-XLPE-AL arm | Single | C, F |
| 20 | 1C-XLPE-AL | Single | B, C, F, G |
| 21 | 3C-XLPE-AL arm | Multi | C, E, D |
| 22 | 1C-XLPE-CU | Single | B, C, F, G |

Exact column ranges per row are held in `cable_config.py`, transcribed
one-for-one from the formulas.

---

## 8. Known quirks preserved verbatim

These are defects in the workbook. They are reproduced, not corrected,
because the brief was to match Excel exactly.

1. **Rows 11 (O11/P11) reference the wrong cells.** O11 tests `G7="Single Core"`
   (G7 is the temperature band) and reads lookup value from `I7`, ref method
   from `J7`, install type from `N7`. P11 likewise uses H7/J7/K7/O7. Both
   evaluate to `#N/A` in the workbook. Reproduced as `#N/A`.
2. **N20 key list is malformed** — its first entry is a combined
   `"Refrence Method B|2 cables 1P ac or dc flat & touching(C)"` inside an
   otherwise plain method list, so Method B never matches on that row.
3. **O/P/Q row 16 uses `J15:J30`** while J16/N16 use `J16:J30` on the same
   sheet — a one-row offset between the columns.
4. **N22 uses `H18:H39` / `J18:J39`** where J22 uses `H25:H39` / `J25:J39`.
5. **`3C-XLPE-Cu` row B9 holds 15**, which is out of sequence between 1 and
   2.5 (almost certainly meant to be 1.5). Left as-is.
6. **Rows 20 and 22 have no O/P/Q formulas** in the sheet, only J/K/N.
   Their size columns render blank.
7. **`1C-PVC-CU` and others contain `-` placeholders**; these are
   non-numeric and are excluded from MIN/MATCH, matching Excel.
8. Voltage drop always uses 400 V base and H7 current regardless of phase.
