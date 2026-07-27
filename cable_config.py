"""
Row-by-row configuration transcribed literally from the Calculator sheet.

Each entry mirrors one row of Calculator rows 7..22. Ranges are given as
(column_letter, first_row, last_row) exactly as the Excel formula writes
them -- including the inconsistencies between columns, which are
intentional (see FORMULAS_PSEUDOCODE.md section 8).

`jk` / `op`  -> ranges used by columns J, K, O, P   (nearest match)
`nq`         -> ranges used by columns N, Q         (next-size-up or nearest)
`size`       -> the mm2 column (always column B) and its row span
"""

M_B = "Refrence Method B"
M_C = "Refrence Method C"
M_D = "Refrence Method D"
M_E = "Refrence Method E"
M_F = "Refrence Method F"
M_G = "Refrence Method G"

# Sub-reference (install type) strings, exactly as in the L7 dropdown
I_2B = "2 cable 1P ac or dc(B)"
I_3B = "3or4 cable 3P ac(B)"
I_2C = "2 cables 1P ac or dc flat & touching(C)"
I_3C = "3or4 cables 3P ac flat & touch ot refoil(C)"
I_D = "1- 3 or 4 core cable 3P ac (D)"
I_E = "1- 3 or 4 core cable 3P ac (E)"
I_GH = "3- 3P ac flat horizontal(G)"
I_GV = "3- 3P ac flat vertical(G)"

PHASE_TYPES = ["Single Phase", "Three Phase"]
CORE_TYPES = ["Single Core", "Multi Core"]
TEMP_BANDS = [
    "26(°C)-30(°C)", "31(°C)-35(°C)", "36(°C)-40(°C)",
    "41(°C)-45(°C)", "46(°C)-50(°C)", "51(°C)-55(°C)",
    "56(°C)-60(°C)", "61(°C)-65(°C)", "66(°C)-70(°C)",
]
REF_METHODS = [M_B, M_C, M_D, M_E, M_F, M_G]
# INSTALL_TYPES = [I_2B, I_3B, I_2C, I_3C, I_D, I_E, I_GH, I_GV]

INSTALL_TYPES = {
    M_B: [
        I_2B,
        I_3B,
    ],

    M_C: [
        I_2C,
        I_3C,
    ],

    M_D: [
        I_D,
    ],

    M_E: [
        I_E,
    ],

    M_F: [
        
    ],

    M_G: [
        I_GH,
        I_GV,
    ],
}

# Temperature correction factors -- Calculator H7 IFS
TEMP_FACTORS = {
    "26(°C)-30(°C)": 1.13,
    "31(°C)-35(°C)": 1.07,
    "36(°C)-40(°C)": 1.00,
    "41(°C)-45(°C)": 0.93,
    "46(°C)-50(°C)": 0.85,
    "51(°C)-55(°C)": 0.76,
    "56(°C)-60(°C)": 0.65,
    "61(°C)-65(°C)": 0.53,
    "66(°C)-70(°C)": 0.38,
}

# Voltage drop table, Calculator R28:S44 (mV per amp per metre)
VOLTAGE_DROP = [
    (1.5, 20.341), (2.5, 13.197), (4, 7.731), (6, 5.191), (10, 3.094),
    (16, 1.982), (25, 1.276), (35, 0.955), (50, 0.715), (70, 0.520),
    (95, 0.394), (120, 0.337), (150, 0.282), (185, 0.241), (240, 0.201),
    (300, 0.177), (400, 0.155),
]

BASE_VOLTAGE = 400.0          # Calculator T column: =400-S
SAFETY_MARGIN = 1.25          # Calculator E7: =D7*1.25
SINGLE_PHASE_VOLTAGE = 220.0  # Calculator D7
THREE_PHASE_VOLTAGE = 400.0   # Calculator D7
THREE_PHASE_SQRT3 = 1.732     # Calculator D7 (hardcoded, not SQRT(3))
POWER_FACTOR = 0.8            # Calculator D7


def _r(col, lo, hi):
    return (col, lo, hi)


# ---------------------------------------------------------------------------
# ROWS: one dict per Calculator row 7..22
#
#   gate      : "Multi" -> "No Data" when Cores == "Single Core"
#               "Single" -> "No Data" when Cores == "Multi Core"
#   jk_keys   : ordered method list used by J/K (and O/P) MATCH
#   jk_ranges : parallel CHOOSE ranges
#   nq_mode   : "next_up" (N/Q use greater-than logic on a combined key)
#               "nearest" (N/Q reuse the nearest-match form)
#   nq_keys   : keys for N/Q MATCH ("A|B" combined, or plain method)
#   nq_ranges : parallel CHOOSE ranges for N/Q
#   op_ranges : ranges for O/P; None -> row has no O/P/Q formula in the sheet
#   size      : (column, lo, hi) mm2 column for INDEX
#   broken    : True -> row's O/P/Q formulas reference wrong cells -> #N/A
# ---------------------------------------------------------------------------

ROWS = [
    {   # Row 7
        "row": 7, "name": "3C-PVC-Cu", "sheet": "3C-PVC-Cu", "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_B, M_C, M_E],
        "jk_ranges": [_r("D", 8, 19), _r("F", 8, 19), _r("H", 8, 19)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_B}|{I_3B}", f"{M_B}|{I_2B}", f"{M_C}|{I_2C}",
                    f"{M_C}|{I_3C}", f"{M_E}|{I_E}"],
        "nq_ranges": [_r("D", 8, 19), _r("C", 8, 19), _r("F", 8, 19),
                      _r("E", 8, 19), _r("H", 8, 19)],
        "op_keys": [M_B, M_C, M_E],
        "op_ranges": [_r("D", 8, 19), _r("F", 8, 19), _r("H", 8, 19)],
        "size": _r("B", 8, 19),
    },
    {   # Row 8
        "row": 8, "name": "3C-XLPE-Cu", "sheet": "3C-XLPE-Cu", "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_B, M_C, M_E],
        "jk_ranges": [_r("D", 8, 19), _r("F", 8, 19), _r("H", 8, 19)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_B}|{I_3B}", f"{M_B}|{I_2B}", f"{M_C}|{I_2C}",
                    f"{M_C}|{I_3C}", f"{M_E}|{I_E}"],
        "nq_ranges": [_r("D", 8, 19), _r("C", 8, 19), _r("F", 8, 19),
                      _r("E", 8, 19), _r("H", 8, 19)],
        "op_keys": [M_B, M_C, M_E],
        "op_ranges": [_r("D", 8, 19), _r("F", 8, 19), _r("H", 8, 19)],
        "size": _r("B", 8, 19),
    },
    {   # Row 9
        "row": 9, "name": "3C-PVC-Al", "sheet": "3C-PVC-Al", "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_B, M_C, M_E],
        "jk_ranges": [_r("D", 8, 18), _r("F", 8, 18), _r("H", 8, 18)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_B}|{I_3B}", f"{M_B}|{I_2B}", f"{M_C}|{I_2C}",
                    f"{M_C}|{I_3C}", f"{M_E}|{I_E}"],
        "nq_ranges": [_r("D", 8, 18), _r("C", 8, 18), _r("F", 8, 18),
                      _r("E", 8, 18), _r("H", 8, 18)],
        "op_keys": [M_B, M_C, M_E],
        "op_ranges": [_r("D", 8, 18), _r("F", 8, 18), _r("H", 8, 18)],
        "size": _r("B", 8, 18),
    },
    {   # Row 10
        "row": 10, "name": "3C-XLPE-Al", "sheet": "3C-XLPE-Al", "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_B, M_C, M_E],
        "jk_ranges": [_r("D", 8, 18), _r("F", 8, 18), _r("H", 8, 18)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_B}|{I_3B}", f"{M_B}|{I_2B}", f"{M_C}|{I_2C}",
                    f"{M_C}|{I_3C}", f"{M_E}|{I_E}"],
        "nq_ranges": [_r("D", 8, 18), _r("C", 8, 18), _r("F", 8, 18),
                      _r("E", 8, 18), _r("H", 8, 18)],
        "op_keys": [M_B, M_C, M_E],
        "op_ranges": [_r("D", 8, 18), _r("F", 8, 18), _r("H", 8, 18)],
        "size": _r("B", 8, 18),
    },
    {   # Row 11 -- O11/P11 reference wrong cells in the sheet -> #N/A
        "row": 11, "name": "3C-XLPE-CU (Al arm)", "sheet": "3C-XLPE-CU (Al arm)",
        "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_C, M_E, M_D],
        "jk_ranges": [_r("D", 14, 30), _r("F", 14, 30), _r("H", 14, 29)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_C}|{I_2C}", f"{M_C}|{I_3C}", f"{M_D}|{I_D}",
                    f"{M_E}|{I_E}"],
        "nq_ranges": [_r("C", 14, 30), _r("D", 14, 30), _r("H", 14, 29),
                      _r("F", 14, 30)],
        "op_keys": [M_C, M_E, M_D],
        "op_ranges": [_r("D", 14, 30), _r("F", 14, 30), _r("H", 14, 29)],
        "size": _r("B", 14, 30),
    },
    {   # Row 12
        "row": 12, "name": "1C-PVC-CU (Al arm)", "sheet": "1C-PVC-CU (Al arm)",
        "gate": "Single", "family": "Single Core",
        "jk_keys": [M_C, M_F],
        "jk_ranges": [_r("D", 15, 27), _r("F", 15, 27)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_C}|{I_2C}", f"{M_C}|{I_3C}"],
        "nq_ranges": [_r("C", 15, 27), _r("D", 15, 27)],
        "op_keys": [M_C, M_F],
        "op_ranges": [_r("D", 15, 27), _r("L", 15, 27)],
        "size": _r("B", 15, 27),
    },
    {   # Row 13
        "row": 13, "name": "3C-PVC-CU (arm)", "sheet": "3C-PVC-CU (arm)",
        "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_C, M_E, M_D],
        "jk_ranges": [_r("D", 14, 30), _r("F", 14, 30), _r("H", 14, 29)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_C}|{I_2C}", f"{M_C}|{I_3C}", f"{M_D}|{I_D}",
                    f"{M_E}|{I_E}"],
        "nq_ranges": [_r("C", 14, 30), _r("D", 14, 30), _r("H", 14, 29),
                      _r("F", 14, 30)],
        "op_keys": [M_C, M_E, M_D],
        "op_ranges": [_r("D", 14, 30), _r("F", 14, 30), _r("H", 14, 29)],
        "size": _r("B", 14, 30),
    },
    {   # Row 14
        "row": 14, "name": "1C-PVC-Al", "sheet": "1C-PVC-AL", "gate": "Single", "family": "Single Core",
        "jk_keys": [M_B, M_C, M_F],
        "jk_ranges": [_r("D", 14, 21), _r("F", 14, 21), _r("K", 14, 21)],
        "nq_mode": "next_up",
        "nq_keys": [M_B, M_C, M_F],
        "nq_ranges": [_r("D", 14, 21), _r("F", 14, 21), _r("K", 14, 21)],
        "op_keys": [M_B, M_C, M_F],
        "op_ranges": [_r("D", 14, 21), _r("F", 14, 21), _r("K", 14, 21)],
        "size": _r("B", 14, 21),
    },
    {   # Row 15
        "row": 15, "name": "1C-PVC-Al arm", "sheet": "1C-PVC-AL arm",
        "gate": "Single", "family": "Single Core",
        "jk_keys": [M_C, M_F],
        "jk_ranges": [_r("D", 15, 22), _r("L", 15, 22)],
        "nq_mode": "next_up",
        "nq_keys": [M_C, M_F],
        "nq_ranges": [_r("D", 15, 22), _r("L", 15, 22)],
        "op_keys": [M_C, M_F],
        "op_ranges": [_r("D", 15, 22), _r("L", 15, 22)],
        "size": _r("B", 15, 22),
    },
    {   # Row 16 -- note O/P/Q use J15:J30 while J/N use J16:J30
        "row": 16, "name": "1C-PVC-CU", "sheet": "1C-PVC-CU", "gate": "Single", "family": "Single Core",
        "jk_keys": [M_B, M_C, M_F],
        "jk_ranges": [_r("C", 15, 30), _r("F", 15, 30), _r("J", 15, 30)],
        "nq_mode": "next_up",
        "nq_keys": [M_B, M_C, M_F],
        "nq_ranges": [_r("C", 15, 30), _r("F", 15, 30), _r("J", 15, 30)],
        "op_keys": [M_B, M_C, M_F],
        "op_ranges": [_r("C", 15, 30), _r("F", 15, 30), _r("J", 15, 30)],
        "size": _r("B", 15, 30),
    },
    {   # Row 17
        "row": 17, "name": "3C-PVC-AL arm",
        "sheet": "3C-PVC-AL arm",
        "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_C, M_E, M_D],
        "jk_ranges": [_r("D", 15, 25), _r("F", 15, 25), _r("H", 16, 25)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_C}|{I_2C}", f"{M_C}|{I_3C}", f"{M_D}|{I_D}",
                    f"{M_E}|{I_E}"],
        "nq_ranges": [_r("C", 15, 25), _r("D", 15, 25), _r("H", 16, 25),
                      _r("F", 15, 25)],
        "op_keys": [M_C, M_E, M_D],
        "op_ranges": [_r("D", 15, 25), _r("F", 15, 25), _r("H", 16, 25)],
        "size": _r("B", 15, 25),
    },
    {   # Row 18
        "row": 18, "name": "1C-XLPE-CU (Al arm)", "sheet": "1C-XLPE-CU (Al arm)",
        "gate": "Single", "family": "Single Core",
        "jk_keys": [M_C, M_F],
        "jk_ranges": [_r("D", 8, 20), _r("L", 8, 20)],
        "nq_mode": "next_up",
        "nq_keys": [M_C, M_F],
        "nq_ranges": [_r("D", 8, 20), _r("L", 8, 20)],
        "op_keys": [M_C, M_F],
        "op_ranges": [_r("D", 8, 20), _r("L", 8, 20)],
        "size": _r("B", 8, 20),
    },
    {   # Row 19
        "row": 19, "name": "1C-XLPE-AL arm", "sheet": "1C-XLPE-AL arm",
        "gate": "Single", "family": "Single Core",
        "jk_keys": [M_C, M_F],
        "jk_ranges": [_r("D", 7, 15), _r("L", 7, 15)],
        "nq_mode": "next_up",
        "nq_keys": [M_C, M_F],
        "nq_ranges": [_r("D", 7, 15), _r("L", 7, 15)],
        "op_keys": [M_C, M_F],
        "op_ranges": [_r("D", 7, 15), _r("L", 7, 15)],
        "size": _r("B", 7, 15),
    },
    {   # Row 20 -- N20's key list is malformed in the sheet (see doc s8.2)
        "row": 20, "name": "1C-XLPE-AL", "sheet": "1C-XLPE-AL", "gate": "Single", "family": "Single Core",
        "jk_keys": [M_B, M_C, M_F, M_G],
        "jk_ranges": [_r("C", 18, 25), _r("F", 18, 25), _r("H", 18, 25),
                      _r("J", 18, 25)],
        "nq_mode": "next_up",
        "nq_keys": [M_B, M_C, M_F, M_G],
        "nq_ranges": [_r("C", 18, 25), _r("F", 18, 25), _r("H", 18, 25),
                      _r("J", 18, 25)],
        "op_keys": [M_B, M_C, M_F, M_G],
        "op_ranges": [_r("C", 18, 25), _r("F", 18, 25), _r("H", 18, 25),
                      _r("J", 18, 25)],
        "size": _r("B", 18, 25),
    },
    {   # Row 21
        "row": 21, "name": "3C-XLPE-AL arm", "sheet": "3C-XLPE-AL arm",
        "gate": "Multi", "family": "Multi Core",
        "jk_keys": [M_C, M_E, M_D],
        "jk_ranges": [_r("D", 14, 24), _r("F", 14, 24), _r("H", 14, 24)],
        "nq_mode": "next_up",
        "nq_keys": [f"{M_C}|{I_2C}", f"{M_C}|{I_3C}", f"{M_D}|{I_D}",
                    f"{M_E}|{I_E}"],
        "nq_ranges": [_r("C", 14, 24), _r("D", 14, 24), _r("H", 14, 24),
                      _r("F", 14, 24)],
        "op_keys": [M_C, M_E, M_D],
        "op_ranges": [_r("D", 14, 24), _r("F", 14, 24), _r("H", 14, 24)],
        "size": _r("B", 14, 24),
    },
    {   # Row 22 -- J uses H25:H39/J25:J39, N uses H18:H39/J18:J39
        "row": 22, "name": "1C-XLPE-CU", "sheet": "1C-XLPE-CU", "gate": "Single", "family": "Single Core",
        "jk_keys": [M_B, M_C, M_F, M_G],
        "jk_ranges": [_r("C", 18, 39), _r("E", 18, 39), _r("H", 18, 39),
                      _r("J", 18, 39)],
        "nq_mode": "next_up",
        "nq_keys": [M_B, M_C, M_F, M_G],
        "nq_ranges": [_r("C", 18, 39), _r("E", 18, 39), _r("H", 18, 39),
                      _r("J", 18, 39)],
        "op_keys": [M_B, M_C, M_F, M_G],
        "op_ranges": [_r("C", 18, 39), _r("E", 18, 39), _r("H", 18, 39),
                      _r("J", 18, 39)],
        "size": _r("B", 18, 39),
    },
]