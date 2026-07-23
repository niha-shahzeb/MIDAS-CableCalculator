"""
Low Voltage AC Cable Size Calculator
Streamlit port of Cable_Size_Calculator_-_Updated.xlsx
"""

import pandas as pd
import streamlit as st

from cable_config import (
    PHASE_TYPES, CORE_TYPES, TEMP_BANDS, REF_METHODS, INSTALL_TYPES,
    TEMP_FACTORS, VOLTAGE_DROP,
)
from engine import calculate

st.set_page_config(
    page_title="Cable Size Calculator",
    page_icon=" ",
    layout="wide",
)

# --------------------------------------------------------------------------
# Styling -- white ground, warm greys, pastel accents
# --------------------------------------------------------------------------
st.markdown("""
<style>
  :root{
    --ink:#2E3238;
    --ink-soft:#6B7280;
    --line:#E6E8EB;
    --mist:#F7F8F9;
    --pastel-blue:#DCE7F2;
    --pastel-sage:#DDE8DF;
    --pastel-sand:#F2E9DC;
    --pastel-rose:#F2E0E0;
  }

  .stApp { background:#FFFFFF; }
  .block-container { padding-top:2.2rem; max-width:1500px; }

  h1,h2,h3,h4 { color:var(--ink); letter-spacing:-.01em; }

  .masthead{
    border-bottom:1px solid var(--line);
    padding-bottom:1rem; margin-bottom:1.6rem;
  }
  .masthead h1{
    font-size:1.65rem; font-weight:650; margin:0;
  }
  .masthead p{
    color:var(--ink-soft); font-size:.86rem; margin:.35rem 0 0;
  }

  .eyebrow{
    font-size:.68rem; font-weight:650; letter-spacing:.11em;
    text-transform:uppercase; color:var(--ink-soft);
    margin:0 0 .6rem;
  }

  .metric{
    background:var(--mist); border:1px solid var(--line);
    border-radius:10px; padding:.85rem 1rem; height:100%;
  }
  .metric .lbl{
    font-size:.7rem; letter-spacing:.06em; text-transform:uppercase;
    color:var(--ink-soft); margin-bottom:.3rem;
  }
  .metric .val{
    font-size:1.5rem; font-weight:640; color:var(--ink);
    font-variant-numeric:tabular-nums; line-height:1.15;
  }
  .metric .sub{ font-size:.72rem; color:var(--ink-soft); margin-top:.15rem; }

  .m-blue{ background:var(--pastel-blue); border-color:#CBDCEF; }
  .m-sage{ background:var(--pastel-sage); border-color:#CBDDCF; }
  .m-sand{ background:var(--pastel-sand); border-color:#E8DAC5; }
  .m-rose{ background:var(--pastel-rose); border-color:#E8CFCF; }

  .note{
    border-left:3px solid var(--pastel-blue);
    background:var(--mist); border-radius:0 8px 8px 0;
    padding:.7rem .95rem; font-size:.8rem; color:var(--ink-soft);
    margin-top:.5rem;
  }

  section[data-testid="stSidebar"]{
    background:var(--mist); border-right:1px solid var(--line);
  }
  section[data-testid="stSidebar"] .block-container{ padding-top:1.6rem; }

  [data-testid="stDataFrame"]{ border:1px solid var(--line); border-radius:10px; }

  .stTabs [data-baseweb="tab-list"]{ gap:.35rem; border-bottom:1px solid var(--line); }
  .stTabs [data-baseweb="tab"]{
    background:transparent; color:var(--ink-soft);
    font-size:.85rem; padding:.4rem .85rem;
  }
  .stTabs [aria-selected="true"]{ color:var(--ink); font-weight:600; }

  hr{ border-color:var(--line); }
  footer, #MainMenu { visibility:hidden; }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.markdown("""
<div class="masthead">
  <h1>Low Voltage AC Cable Size Calculator</h1>
  <p>Ampacities from BS 7671 (IEE Wiring Regulations, 17th ed.).
     Temperature correction per NEC 2017 Table 310.15(B)(2)(b), 40 °C base.</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<p class="eyebrow">Load</p>', unsafe_allow_html=True)
    kw = st.number_input("Equipment rating (kW)", min_value=0.0,
                         value=50.0, step=1.0, format="%.2f")
    phase_type = st.selectbox("Phase type", PHASE_TYPES, index=1)

    st.markdown('<p class="eyebrow">Cable</p>', unsafe_allow_html=True)
    core_type = st.selectbox("Cable cores", CORE_TYPES, index=1)
    temp_band = st.selectbox("Ambient temperature range", TEMP_BANDS, index=4)

    st.markdown('<p class="eyebrow">Installation</p>', unsafe_allow_html=True)
    ref_method = st.selectbox("Reference method", REF_METHODS, index=3)
    install_type = st.selectbox("Sub reference selection", INSTALL_TYPES, index=5)
    length = st.number_input("Cable length (m)", min_value=0.0,
                             value=50.0, step=1.0, format="%.1f")

    st.caption("Conductor temperature 75 °C. Three-phase assumes 400 V "
               "and 0.8 power factor; single-phase assumes 220 V.")


summary, rows = calculate(kw, phase_type, core_type, temp_band,
                          ref_method, install_type, length)


# --------------------------------------------------------------------------
# Summary strip
# --------------------------------------------------------------------------
def metric(col, label, value, sub, tone):
    col.markdown(
        f'<div class="metric {tone}"><div class="lbl">{label}</div>'
        f'<div class="val">{value}</div><div class="sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def num(v, dp=2):
    return "—" if v is None else f"{v:,.{dp}f}"


c1, c2, c3, c4 = st.columns(4)
metric(c1, "Equipment load", num(summary["load_amps"]) + " A",
       f"{kw:g} kW · {phase_type}", "m-blue")
metric(c2, "Required amps", num(summary["required_amps"]) + " A",
       "with 25% safety margin", "m-sage")
metric(c3, "Temp. corrected", num(summary["corrected_amps"]) + " A",
       f"factor {summary['temp_factor']}", "m-sand")
metric(c4, "Cable length", f"{length:g} m",
       "for voltage drop", "m-rose")

st.write("")


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------
tab_res, tab_vd, tab_data, tab_notes = st.tabs(
    ["Cable options", "Voltage drop", "Reference data", "Instructions"]
)

with tab_res:
    st.markdown('<p class="eyebrow">Options by construction</p>',
                unsafe_allow_html=True)

    df = pd.DataFrame([{
        "Cable type": r["name"],
        "As per equipment load": r["J"],
        "As per NEC": r["K"],
        "As per NEC temp. correction": r["N"],
        "Size — equipment load (mm²)": r["O"],
        "Size — NEC temp. conditions (mm²)": r["P"],
        "Size — NEC temp. correction (mm²)": r["Q"],
    } for r in rows])

    st.dataframe(df, use_container_width=True, hide_index=True,
                 height=(len(df) + 1) * 35 + 3)

    st.markdown(
        '<div class="note"><b>No Data</b> means the construction does not '
        'match the selected cable cores. <b>#N/A</b> means the selected '
        'reference method or sub reference is not tabulated for that '
        'construction — the same result the spreadsheet returns.</div>',
        unsafe_allow_html=True,
    )

with tab_vd:
    st.markdown('<p class="eyebrow">Drop across the run</p>',
                unsafe_allow_html=True)

    vd = pd.DataFrame([{
        "Cable type": r["name"],
        "Size (mm²)": r["Q"],
        "Drop per metre (mV/A/m)": r["R"],
        "Total voltage drop (V)": round(r["S"], 3),
        "Final voltage (V)": round(r["T"], 2),
        "Drop (%)": round(r["S"] / 400 * 100, 2),
    } for r in rows])

    st.dataframe(vd, use_container_width=True, hide_index=True,
                 height=(len(vd) + 1) * 35 + 3)

    st.markdown(
        '<div class="note">Total drop = length × temperature-corrected amps '
        '× drop per metre ÷ 1000. Final voltage is measured against a '
        '400 V base, as in the source workbook.</div>',
        unsafe_allow_html=True,
    )

with tab_data:
    st.markdown('<p class="eyebrow">Temperature correction factors</p>',
                unsafe_allow_html=True)
    st.dataframe(
        pd.DataFrame({"Ambient range": list(TEMP_FACTORS.keys()),
                      "Factor": list(TEMP_FACTORS.values())}),
        use_container_width=True, hide_index=True, height=353,
    )

    st.markdown('<p class="eyebrow">Voltage drop table</p>',
                unsafe_allow_html=True)
    st.dataframe(
        pd.DataFrame(VOLTAGE_DROP, columns=["Size (mm²)", "mV/A/m"]),
        use_container_width=True, hide_index=True, height=353,
    )

    st.caption("Full ampacity tables are in the data/ folder as CSV, one file "
               "per cable construction.")

with tab_notes:
    st.markdown("""
This calculator is designed using NEC 2017; current-carrying capacities come
from BS 7671, 17th edition of the IEE Wiring Regulations.

- Ambient temperature base is 40 °C, from NEC 2017 Table 310.15(B)(2)(b).
- Enter the load and select the phase type; ampacities are shown against the
  equipment load and against NEC.
- Moving the ambient range above or below 40 °C changes the temperature
  correction factor.
- The last three size columns show ampacities as per equipment load, as per
  NEC, and as per degrading (temperature correction factor).

**Voltage ranges (IEC 60038 / IEC 61140)**

| Class | Range |
|---|---|
| Extra Low Voltage (ELV) | Below 50 V AC or 120 V DC |
| Low Voltage (LV) | 50–1,000 V AC or 120–1,500 V DC |
| Medium Voltage (MV) | 1 kV–35 kV (sometimes to 52 kV) |
| High Voltage (HV) | 35 kV–230 kV |
| Extra High Voltage (EHV) | 230 kV–800 kV |
| Ultra High Voltage (UHV) | Above 800 kV |
""")
