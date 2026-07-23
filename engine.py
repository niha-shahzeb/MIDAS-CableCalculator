"""
Calculation engine. Reproduces the Calculator sheet cell-for-cell.

Excel semantics that matter here and are preserved deliberately:
  * MATCH(...,0) is exact; no match -> #N/A propagates through the row.
  * MIN / MATCH ignore text cells ("-" placeholders) in the range.
  * MATCH returns the FIRST occurrence when values tie.
  * LOOKUP(v, sizes, drops) is the approximate vector form: it returns the
    entry for the largest size <= v, and errors if v is below the first.
"""

import csv
import os
from functools import lru_cache

from cable_config import (
    ROWS, TEMP_FACTORS, VOLTAGE_DROP, BASE_VOLTAGE, SAFETY_MARGIN,
    SINGLE_PHASE_VOLTAGE, THREE_PHASE_VOLTAGE, THREE_PHASE_SQRT3, POWER_FACTOR,
)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

NA = "#N/A"
NO_DATA = "No Data"


# --------------------------------------------------------------------------
# Sheet access
# --------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _load_sheet(name):
    """Load a sheet CSV into {(col_letter, row_number): value}, 1-indexed."""
    path = os.path.join(DATA_DIR, name + ".csv")
    grid = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r_idx, row in enumerate(csv.reader(f), start=1):
            for c_idx, val in enumerate(row, start=1):
                grid[(_col_letter(c_idx), r_idx)] = val
    return grid


def _col_letter(idx):
    letters = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def _to_number(raw):
    """Return float, or None for blanks and text such as '-'."""
    if raw is None:
        return None
    s = str(raw).strip()
    if s == "" or s == "-":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def read_range(sheet, rng):
    """Return the raw values of a (col, lo, hi) range as a list."""
    col, lo, hi = rng
    grid = _load_sheet(sheet)
    return [grid.get((col, r)) for r in range(lo, hi + 1)]


def read_numeric_range(sheet, rng):
    """Same, but text/blank become None (invisible to MIN/MATCH, as in Excel)."""
    return [_to_number(v) for v in read_range(sheet, rng)]


# --------------------------------------------------------------------------
# Excel primitives
# --------------------------------------------------------------------------

def excel_match_exact(value, options):
    """MATCH(value, {...}, 0) -> 1-based index, or None for #N/A."""
    for i, opt in enumerate(options, start=1):
        if opt == value:
            return i
    return None


def nearest_match(values, lookup_value):
    """
    diff      = ABS(array - value)
    min_diff  = MIN(diff)
    match_row = MATCH(min_diff, diff, 0)      -- first minimum
    Returns (index0, amp_value) or None if the array holds no numbers.
    """
    best_i, best_diff = None, None
    for i, v in enumerate(values):
        if v is None:
            continue
        d = abs(v - lookup_value)
        if best_diff is None or d < best_diff:
            best_i, best_diff = i, d
    if best_i is None:
        return None
    return best_i, values[best_i]


def next_up_match(values, lookup_value):
    """
    greater   = values strictly greater than lookup_value
    min_value = MIN(greater)
    match_row = MATCH(min_value, array, 0)    -- first occurrence
    Returns (index0, amp_value) or None when nothing exceeds the value.
    """
    greater = [v for v in values if v is not None and v > lookup_value]
    if not greater:
        return None
    min_value = min(greater)
    for i, v in enumerate(values):
        if v is not None and v == min_value:
            return i, v
    return None


def excel_lookup_vd(size):
    """
    LOOKUP(size, R28:R44, S28:S44) wrapped in IFERROR(...,0).
    Approximate vector match: the largest size <= the argument.
    """
    try:
        s = float(size)
    except (TypeError, ValueError):
        return 0.0
    result = None
    for tbl_size, drop in VOLTAGE_DROP:
        if tbl_size <= s:
            result = drop
        else:
            break
    return 0.0 if result is None else result


def fmt_number(v):
    """Render 80.0 as '80' and 19.5 as '19.5', matching Excel's & operator."""
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


# --------------------------------------------------------------------------
# Input columns D, E, H
# --------------------------------------------------------------------------

def equipment_load_amps(kw, phase_type):
    """Calculator D7."""
    if kw is None:
        return None
    if phase_type == "Single Phase":
        return kw * 1000.0 / SINGLE_PHASE_VOLTAGE
    if phase_type == "Three Phase":
        return kw * 1000.0 / (THREE_PHASE_SQRT3 * THREE_PHASE_VOLTAGE * POWER_FACTOR)
    return None


def required_amps(load_amps):
    """Calculator E7 = D7 * 1.25."""
    return None if load_amps is None else load_amps * SAFETY_MARGIN


def corrected_amps(req_amps, temp_band):
    """Calculator H7 = E7 / factor(band)."""
    if req_amps is None:
        return None
    factor = TEMP_FACTORS.get(temp_band)
    if not factor:
        return None
    return req_amps / factor


# --------------------------------------------------------------------------
# One calculator row
# --------------------------------------------------------------------------

def _gate_blocks(cfg, core_type):
    if cfg["gate"] == "Multi" and core_type == "Single Core":
        return True
    if cfg["gate"] == "Single" and core_type == "Multi Core":
        return True
    return False


def _resolve(cfg, keys, ranges, key_value):
    """MATCH the key then CHOOSE the range. Returns numeric list or None."""
    if keys is None or ranges is None:
        return None
    idx = excel_match_exact(key_value, keys)
    if idx is None or idx > len(ranges):
        return None
    return read_numeric_range(cfg["sheet"], ranges[idx - 1])


def compute_row(cfg, inputs):
    """
    Produce columns J, K, N, O, P, Q, R, S, T for one construction row.
    Returns a dict of display strings / numbers.
    """
    core_type = inputs["core_type"]
    ref_method = inputs["ref_method"]
    install_type = inputs["install_type"]
    d_val = inputs["load_amps"]
    e_val = inputs["required_amps"]
    h_val = inputs["corrected_amps"]
    length = inputs["length"]

    out = {
        "row": cfg["row"], "name": cfg["name"],
        "J": NO_DATA, "K": NO_DATA, "N": NO_DATA,
        "O": NO_DATA, "P": NO_DATA, "Q": NO_DATA,
        "R": 0.0, "S": 0.0, "T": BASE_VOLTAGE,
    }

    gated = _gate_blocks(cfg, core_type)

    if gated:
        # K15's IF tests the literal 6 against "Multi Core", which is never
        # true, so that one cell evaluates its lookup even when the row is
        # otherwise gated -- and errors, because CHOOSE gets no match.
        if cfg.get("k_gate_disabled"):
            out["K"] = NA
        out["R"] = 0.0
        out["S"] = 0.0
        out["T"] = BASE_VOLTAGE
        return out

    sizes = read_range(cfg["sheet"], cfg["size"])

    # ---- Columns J and K: nearest match, labelled with the cable name -----
    jk_key = ref_method
    jk_arr = _resolve(cfg, cfg["jk_keys"], cfg["jk_ranges"], jk_key)

    for col, lookup in (("J", d_val), ("K", e_val)):
        if jk_arr is None or lookup is None:
            out[col] = NA
            continue
        hit = nearest_match(jk_arr, lookup)
        jk_name = cfg.get("jk_name", cfg["name"])
        out[col] = NA if hit is None else f"{fmt_number(hit[1])}A: {jk_name}"

    # ---- Column N: next-size-up (or nearest for the rows written that way)
    if cfg["nq_mode"] == "next_up":
        nq_key = f"{ref_method}|{install_type}"
    else:
        nq_key = ref_method if "|" not in "".join(cfg["nq_keys"]) else f"{ref_method}|{install_type}"
        # Rows whose key list mixes plain and combined entries (row 20) must be
        # tried both ways, exactly as MATCH would against that literal list.
        if excel_match_exact(nq_key, cfg["nq_keys"]) is None:
            nq_key = ref_method

    nq_arr = _resolve(cfg, cfg["nq_keys"], cfg["nq_ranges"], nq_key)

    if nq_arr is None or h_val is None:
        out["N"] = NA
        out["Q"] = NA
        q_size = None
    else:
        matcher = next_up_match if cfg["nq_mode"] == "next_up" else nearest_match
        hit = matcher(nq_arr, h_val)
        if hit is None:
            out["N"] = NA
            out["Q"] = NA
            q_size = None
        else:
            idx0, amp = hit
            out["N"] = f"{fmt_number(amp)}A: {cfg['name']}"
            raw_size = sizes[idx0] if idx0 < len(sizes) else None
            q_size = _to_number(raw_size)
            out["Q"] = fmt_number(q_size) if q_size is not None else NA

    # ---- Columns O and P: nearest match, labelled with the mm2 size -------
    if cfg.get("broken_op"):
        # O11/P11 point at the wrong cells in the workbook and yield #N/A.
        out["O"] = NA
        out["P"] = NA
    elif cfg["op_ranges"] is None:
        # Rows 20 and 22 carry no O/P/Q formula at all.
        out["O"] = ""
        out["P"] = ""
        out["Q"] = ""
        q_size = None
    else:
        op_arr = _resolve(cfg, cfg["op_keys"], cfg["op_ranges"], ref_method)
        for col, lookup in (("O", d_val), ("P", e_val)):
            if op_arr is None or lookup is None:
                out[col] = NA
                continue
            hit = nearest_match(op_arr, lookup)
            if hit is None:
                out[col] = NA
                continue
            idx0, amp = hit
            raw_size = sizes[idx0] if idx0 < len(sizes) else None
            size_num = _to_number(raw_size)
            out[col] = f"{fmt_number(amp)}A: {fmt_number(size_num)} mm²"

    # ---- Columns R, S, T: voltage drop -----------------------------------
    out["R"] = excel_lookup_vd(q_size) if q_size is not None else 0.0
    current = h_val if h_val is not None else 0.0
    out["S"] = (length * current * out["R"]) / 1000.0 if length is not None else 0.0
    out["T"] = BASE_VOLTAGE - out["S"]

    return out


def calculate(kw, phase_type, core_type, temp_band, ref_method,
              install_type, length):
    """Run the whole Calculator sheet. Returns (summary_dict, [row_dicts])."""
    d_val = equipment_load_amps(kw, phase_type)
    e_val = required_amps(d_val)
    h_val = corrected_amps(e_val, temp_band)

    inputs = {
        "core_type": core_type,
        "ref_method": ref_method,
        "install_type": install_type,
        "load_amps": d_val,
        "required_amps": e_val,
        "corrected_amps": h_val,
        "length": length,
    }

    summary = {
        "load_amps": d_val,
        "required_amps": e_val,
        "corrected_amps": h_val,
        "temp_factor": TEMP_FACTORS.get(temp_band),
    }
    return summary, [compute_row(cfg, inputs) for cfg in ROWS]
