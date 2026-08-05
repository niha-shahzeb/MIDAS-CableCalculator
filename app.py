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
st.markdown("""
<style>
  :root{
    --red:#B81B1C;
    --white:#FFFFFF;
  }

  .stApp{
    background:var(--white);
  }

  h1,h2,h3,h4{
    color:var(--red);
  }

  .masthead h1{
    color:var(--red);
    font-size:2.6rem;
    font-weight:650;
    margin:0;
  }

  /* =========================
      INPUT PANEL
  ==========================*/

  .panel{
    background:var(--red);
    color:var(--white);
    border-radius:1px;
    padding:0.2rem;
    margin-bottom:1.4rem;
    
  }

  .eyebrow,
  .field{
    color:var(--black);
    font-weight:700;
    text-transform:uppercase;
    
  }

  /* =========================
      SUMMARY BOXES
  ==========================*/

  .stat{
    background:var(--red);
    color:var(--white);
    border-radius:10px;
    padding:1rem;
  }

  .stat .lbl,
  .stat .val,
  .stat .sub{
    color:var(--white);
  }

  /* =========================
      NOTE
  ==========================*/

  .note{
    background:var(--red);
    color:var(--white);
    border-left:5px solid var(--white);
    border-radius:8px;
    padding:.8rem 1rem;
  }

  /* =========================
      SELECT BOXES
  ==========================*/

  .stSelectbox .react-aria-ComboBox > div[role="group"]{
      border:2px solid #B81B1C !important;
      border-radius:8px !important;
      background:#FFFFFF !important;
      box-shadow:none !important;
      overflow:hidden;
  }

  .stSelectbox .react-aria-ComboBox > div[role="group"]:hover{
      border-color:#B81B1C !important;
  }

  .stSelectbox .react-aria-ComboBox > div[role="group"]:focus-within{
      border-color:#B81B1C !important;
      box-shadow:none !important;
  }

  .stSelectbox input{
      border:none !important;
      outline:none !important;
      background:#FFFFFF !important;
      color:#000000 !important;
  }

  .stSelectbox button{
      border:none !important;
      background:#FFFFFF !important;
  }

  .stSelectbox svg{
      color:#B81B1C !important;
      fill:#B81B1C !important;
  }

  /* =========================
      NUMBER INPUTS
  ==========================*/

  .stNumberInput input{
      background:#FFFFFF !important;
      color:#000000 !important;
      -webkit-text-fill-color:#000000 !important;
      border:2px solid #B81B1C !important;
      border-radius:8px !important;
  }

  .stNumberInput button{
      background:#B81B1C !important;
      color:#FFFFFF !important;
  }

  /* =========================
      DATAFRAME
  ==========================*/

  [data-testid="stDataFrame"]{
      border:2px solid #B81B1C;
      border-radius:10px;
      overflow:hidden;
  }


  hr{
      border-color:#B81B1C;
  }

  footer,
  #MainMenu,
  [data-testid="stSidebar"]{
      display:none;
  }

</style>
""", unsafe_allow_html=True)

header_left, header_right = st.columns([6, 1], vertical_alignment="center")


with header_left:
  st.markdown("""
  <div class="masthead">
    <h1>Cable Size Calculator</h1>
  </div>
  """, unsafe_allow_html=True)


with header_right:
    st.image("Logo.png", width=120)

# --------------------------------------------------------------------------
# Inputs -- on the main page, a heading above every field
# --------------------------------------------------------------------------
def field(label):
    st.markdown(f'<p class="field">{label}</p>', unsafe_allow_html=True)


st.markdown('<div class="panel">', unsafe_allow_html=True)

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
    ref_method = st.selectbox(
        "ref",
        ["Select Reference Method"] + REF_METHODS,
        index=0,
        label_visibility="collapsed",
    )

    if ref_method != "Select Reference Method":
        st.markdown(
            """
            <div style="
                margin-top:6px;
                font-size:15px;
                color:#000000;
                line-height:1.45;
            ">
                <b style="color:#FFFFFF;">Reference Methods</b><br>
                <b>B</b> – Enclosed in conduit on a wall or in trunking etc.<br>
                <b>C</b> – Clipped direct.<br>
                <b>D</b> – Direct in ground or in ducting in ground, in or around buildings.<br>
                <b>E</b> – In free air or on a perforated cable tray (horizontal or vertical).
            </div>
            """,
            unsafe_allow_html=True,
        )
    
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
stat(c2, "Required amps (with 25% safety margin)", num(summary["required_amps"]) + " A")
stat(c3, "Temp. corrected  (as per NEC 2017) Ambient Temp. 40 (°C)", num(summary["corrected_amps"]) + " A")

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
st.markdown(
    """
    <div style="margin-top: 20px; color: black; font-size: 15px;">
        <h4 style="color: black;">Instructions</h4>
        <p>
        1) This calculator is designed using the standards of NEC Code 2017, and current carrying capacities are taken from BS-7671, 17th Edition of IEE Wiring Regulations.
        </p>
        <p>
        2) The ambient temperature used for this calculator is taken from NEC Code 2017 Table 310.15(B)(2)(b), where the ambient temperature is considered as 40°C.
        </p>
        <p>
        3) After entering the load and selecting the phase type (Single Phase or Three Phase), ampacities will be displayed according to equipment load and NEC requirements.
        </p>
        <p>
        4) If the ambient temperature is decreased below 40°C or increased above 40°C, the temperature correction factor will also change accordingly.
        </p>
        <p>
        5) The last three columns (K, L, M) show cable ampacities according to equipment load, NEC standards, and degradation due to temperature correction factors.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)