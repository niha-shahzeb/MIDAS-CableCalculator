"""
Low Voltage AC Cable Size Calculator
Streamlit port of Cable_Size_Calculator_-_Updated.xlsx
"""

import pandas as pd
import streamlit as st

from cable_config import (
    PHASE_TYPES, CORE_TYPES, TEMP_BANDS, REF_METHODS, INSTALL_TYPES,
)
from engine import calculate

st.set_page_config(
    page_title="Cable Size Calculator",
    page_icon="⚡",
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
  .masthead h1{ font-size:1.65rem; font-weight:650; margin:0; }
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

  .note{
    border-left:3px solid var(--pastel-blue);
    background:var(--mist); border-radius:0 8px 8px 0;
    padding:.7rem .95rem; font-size:.8rem; color:var(--ink-soft);
    margin-top:.75rem;
  }

  /* Sidebar: one heading above each input */
  section[data-testid="stSidebar"]{
    background:var(--mist); border-right:1px solid var(--line);
  }
  section[data-testid="stSidebar"] .block-container{ padding-top:1.6rem; }
  section[data-testid="stSidebar"] label{ display:none; }

  .field{
    font-size:.7rem; font-weight:650; letter-spacing:.08em;
    text-transform:uppercase; color:var(--ink-soft);
    margin:.9rem 0 .3rem;
  }
  .field:first-of-type{ margin-top:0; }

  [data-testid="stDataFrame"]{ border:1px solid var(--line); border-radius:10px; }

  hr{ border-color:var(--line); }
  footer, #MainMenu { visibility:hidden; }
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="masthead">
  <h1>Low Voltage AC Cable Size Calculator</h1>
  <p>Ampacities from BS 7671 (IEE Wiring Regulations, 17th ed.).
     Temperature correction per NEC 2017 Table 310.15(B)(2)(b), 40 °C base.</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Inputs -- a heading above every field
# --------------------------------------------------------------------------
def field(label):
    st.markdown(f'<p class="field">{label}</p>', unsafe_allow_html=True)


with st.sidebar:
    field("Equipment rating (kW)")
    kw = st.number_input("Equipment rating", min_value=0.0,
                         value=50.0, step=1.0, format="%.2f",
                         label_visibility="collapsed")

    field("Phase type")
    phase_type = st.selectbox("Phase type", PHASE_TYPES, index=1,
                              label_visibility="collapsed")

    field("Cable cores")
    core_type = st.selectbox("Cable cores", CORE_TYPES, index=1,
                             label_visibility="collapsed")

    field("Ambient temperature range (°C)")
    temp_band = st.selectbox("Ambient temperature", TEMP_BANDS, index=4,
                             label_visibility="collapsed")

    field("Reference method")
    ref_method = st.selectbox("Reference method", REF_METHODS, index=3,
                              label_visibility="collapsed")

    field("Sub reference selection")
    install_type = st.selectbox("Sub reference selection", INSTALL_TYPES,
                                index=5, label_visibility="collapsed")

    field("Cable length (m)")
    length = st.number_input("Cable length", min_value=0.0,
                             value=50.0, step=1.0, format="%.1f",
                             label_visibility="collapsed")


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


c1, c2, c3 = st.columns(3)
metric(c1, "Equipment load", num(summary["load_amps"]) + " A",
       f"{kw:g} kW · {phase_type}", "m-blue")
metric(c2, "Required amps", num(summary["required_amps"]) + " A",
       "with 25% safety margin", "m-sage")
metric(c3, "Temp. corrected", num(summary["corrected_amps"]) + " A",
       f"factor {summary['temp_factor']}", "m-sand")

st.write("")


# --------------------------------------------------------------------------
# Results -- single table
# --------------------------------------------------------------------------
df = pd.DataFrame([{
    "Cable type": r["name"],
    "Cable options as per NEC temp. correction": r["N"],
    "Cable size as per NEC temp. correction (mm²)": r["Q"],
    "Voltage drop per meter (mV/A/m)": r["R"],
    "Total voltage drop (V)": round(r["S"], 3),
    "Final voltage (V)": round(r["T"], 2),
} for r in rows])

st.dataframe(df, use_container_width=True, hide_index=True,
             height=(len(df) + 1) * 35 + 3)

st.markdown(
    '<div class="note"><b>No Data</b> means the construction does not match '
    'the selected cable cores. <b>#N/A</b> means the selected reference '
    'method or sub reference is not tabulated for that construction — the '
    'same result the spreadsheet returns.</div>',
    unsafe_allow_html=True,
)
