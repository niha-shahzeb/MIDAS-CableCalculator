"""
Low Voltage AC Cable Size Calculator
Streamlit port of Cable_Size_Calculator_-_Updated.xlsx
Discrepancies present in the source workbook are corrected -- see
FORMULAS_PSEUDOCODE.md section 8.
"""

import pandas as pd
import streamlit as st

from cable_config import (
    PHASE_TYPES, CORE_TYPES, TEMP_BANDS, REF_METHODS, INSTALL_TYPES,
)
from engine import calculate

st.set_page_config(
    page_title="Cable Size Calculator",
    page_icon="",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------------------------------
# Styling -- strictly white, grey and black
# --------------------------------------------------------------------------
st.markdown("""
<style>
  :root{
    --ink:#1F2225;
    --ink-mid:#4A4F55;
    --ink-soft:#767C83;
    --line:#E3E5E8;
    --line-strong:#CFD2D6;
    --mist:#F5F6F7;
    --mist-deep:#ECEEEF;
  }

  .stApp { background:#FFFFFF; }
  .block-container { padding-top:2rem; padding-bottom:3rem; max-width:1440px; }

  h1,h2,h3,h4 { color:var(--ink); letter-spacing:-.01em; }

  .masthead{ border-bottom:1px solid var(--line-strong); padding-bottom:1rem;
             margin-bottom:1.5rem; }
  .masthead h1{ font-size:1.6rem; font-weight:650; margin:0; }
  .masthead p{ color:var(--ink-soft); font-size:.85rem; margin:.35rem 0 0; }

  .panel{
    border:1px solid var(--line); border-radius:10px;
    background:var(--mist); padding:1.1rem 1.25rem .4rem;
    margin-bottom:1.4rem;
  }

  .eyebrow{
    font-size:.68rem; font-weight:700; letter-spacing:.11em;
    text-transform:uppercase; color:var(--ink-soft); margin:0 0 .9rem;
  }

  .field{
    font-size:.7rem; font-weight:650; letter-spacing:.05em;
    text-transform:uppercase; color:var(--ink-mid);
    margin:0 0 .3rem;
  }

  .stat{
    border:1px solid var(--line); border-radius:10px;
    background:#FFFFFF; padding:.8rem 1rem;
  }
  .stat .lbl{
    font-size:.68rem; letter-spacing:.07em; text-transform:uppercase;
    color:var(--ink-soft); margin-bottom:.25rem;
  }
  .stat .val{
    font-size:1.45rem; font-weight:640; color:var(--ink);
    font-variant-numeric:tabular-nums; line-height:1.15;
  }
  .stat .sub{ font-size:.72rem; color:var(--ink-soft); margin-top:.15rem; }

  .note{
    border-left:3px solid var(--line-strong); background:var(--mist);
    border-radius:0 8px 8px 0; padding:.7rem .95rem;
    font-size:.79rem; color:var(--ink-soft); margin-top:.8rem;
  }

  /* Monochrome form controls */
  div[data-baseweb="select"] > div{
    background:#FFFFFF !important; border-color:var(--line-strong) !important;
    border-radius:8px !important;
  }
  div[data-baseweb="select"] svg{ color:var(--ink-soft) !important; }
  .stNumberInput input{
    background:#FFFFFF !important; color:var(--ink) !important;
    border-radius:8px !important;
  }
  .stNumberInput button{ background:var(--mist-deep) !important;
                         color:var(--ink-mid) !important; }
  [data-baseweb="menu"] li:hover{ background:var(--mist-deep) !important; }

  [data-testid="stDataFrame"]{ border:1px solid var(--line); border-radius:10px; }

  hr{ border-color:var(--line); }
  footer, #MainMenu, [data-testid="stSidebar"] { display:none; }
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
# Inputs -- on the main page, a heading above every field
# --------------------------------------------------------------------------
def field(label):
    st.markdown(f'<p class="field">{label}</p>', unsafe_allow_html=True)


st.markdown('<div class="panel">', unsafe_allow_html=True)
st.markdown('<p class="eyebrow">Inputs</p>', unsafe_allow_html=True)

r1c1, r1c2, r1c3, r1c4 = st.columns(4)

with r1c1:
    field("Equipment rating (kW)")
    kw = st.number_input("kw", min_value=0.0, value=50.0, step=1.0,
                         format="%.2f", label_visibility="collapsed")
with r1c2:
    field("Phase type")
    phase_type = st.selectbox("phase", PHASE_TYPES, index=1,
                              label_visibility="collapsed")
with r1c3:
    field("Cable cores")
    if phase_type=="Three Phase":
        core_options=["Multi Core"]
    else:
        core_options=["Single Core", "Multi Core"]
    core_type = st.selectbox("cores", core_options,
                             label_visibility="collapsed")
with r1c4:
    field("Ambient temperature (°C)")
    temp_band = st.selectbox("temp", TEMP_BANDS, index=4,
                             label_visibility="collapsed")

r2c1, r2c2, r2c3 = st.columns([1, 2, 1])

with r2c1:
    field("Reference method")
    ref_method = st.selectbox("ref", REF_METHODS, index=3,
                              label_visibility="collapsed")
with r2c2:
    field("Sub reference selection")
    sub_reference_options = INSTALL_TYPES.get(ref_method, [])
    if sub_reference_options:
        install_type = st.selectbox(
            "sub",
            sub_reference_options,
            label_visibility="collapsed",
        )
    else:
        install_type = None
        st.selectbox(
            "sub",
            ["No sub-reference required"],
            index=0,
            disabled=True,
            label_visibility="collapsed",
        )
        
with r2c3:
    field("Cable length (m)")
    length = st.number_input("len", min_value=0.0, value=50.0, step=1.0,
                             format="%.1f", label_visibility="collapsed")

st.markdown('</div>', unsafe_allow_html=True)


summary, rows = calculate(kw, phase_type, core_type, temp_band,
                          ref_method, install_type, length)


# --------------------------------------------------------------------------
# Summary
# --------------------------------------------------------------------------
def stat(col, label, value):
    col.markdown(
        f'<div class="stat"><div class="lbl">{label}</div>'
        f'<div class="val">{value}</div></div>',
        unsafe_allow_html=True,
    )


def num(v, dp=2):
    return "—" if v is None else f"{v:,.{dp}f}"


c1, c2, c3 = st.columns(3)
stat(c1, "Equipment load", num(summary["load_amps"]) + " A")
stat(c2, "Required amps", num(summary["required_amps"]) + " A")
stat(c3, "Temp. corrected", num(summary["corrected_amps"]) + " A")

st.write("")

# --------------------------------------------------------------------------
# Results -- only rows matching the selected core type
# --------------------------------------------------------------------------
visible = [r for r in rows if not r["filtered"]]

df = pd.DataFrame([{
    "Cable type": r["name"],
    "Cable options as per NEC temp. correction": r["N"],
    "Cable size as per NEC temp. correction (mm²)": r["Q"],
    "Voltage drop per meter (mV/A/m)": r["R"],
    "Total voltage drop (V)": round(r["S"], 3),
    "Final voltage (V)": round(r["T"], 2),
} for r in visible])

st.dataframe(df, use_container_width=True, hide_index=True,
             height=(len(df) + 1) * 35 + 3)

st.markdown(
    f'<div class="note">Showing {len(visible)} {core_type.lower()} '
    'constructions. <b>#N/A</b> means the selected reference method or sub '
    'reference is not tabulated for that construction.</div>',
    unsafe_allow_html=True,
)