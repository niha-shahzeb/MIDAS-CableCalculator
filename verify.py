import openpyxl
from engine import calculate

p='/mnt/user-data/uploads/Cable_Size_Calculator_-_Updated.xlsx'
wv=openpyxl.load_workbook(p, data_only=True)
ws=wv['Calculator']

s,rows = calculate(kw=50, phase_type='Three Phase', core_type='Multi Core',
    temp_band='46(°C)-50(°C)', ref_method='Refrence Method E',
    install_type='1- 3 or 4 core cable 3P ac (E)', length=50)

print(f"D7 excel={ws['D7'].value!r}  py={s['load_amps']!r}")
print(f"E7 excel={ws['E7'].value!r}  py={s['required_amps']!r}")
print(f"H7 excel={ws['H7'].value!r}  py={s['corrected_amps']!r}")
print()
ok=fail=0
for r in rows:
    n=r['row']
    for col in ['J','K','N','O','P','Q','R','S','T']:
        ex = ws[f'{col}{n}'].value
        py = r[col]
        if ex is None: continue
        if isinstance(ex,(int,float)) and isinstance(py,(int,float)):
            match = abs(ex-py) < 1e-6
        else:
            match = str(ex).strip()==str(py).strip()
        if match: ok+=1
        else:
            fail+=1
            print(f"  MISMATCH {col}{n}: excel={ex!r}  py={py!r}")
print(f"\nmatched={ok} mismatched={fail}")
