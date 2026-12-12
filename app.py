import json
from datetime import datetime
from dataclasses import asdict
import streamlit as st
from alignment_app.engine import Geometry, Readings, calculate, movement_text

st.set_page_config(page_title='Field Alignment Assistant', page_icon='⚙️', layout='wide')
st.title('⚙️ Field Alignment Assistant')
st.caption('Bore & Face | Inch-based | Prototype engineering calculation engine')
st.warning('ENGINEERING VALIDATION REQUIRED: Default sign conventions and measurement-plane assumptions have NOT been verified against the OEM software. Do not use calculated moves for live equipment until validated and approved.')

example = {
    'target_bore': Readings(0.0, 0.069, 0.138, 0.069),
    'target_face': Readings(0.0, -0.002, -0.004, -0.002),
    'actual_bore': Readings(0.0, 0.025, 0.053, 0.028),
    'actual_face': Readings(0.0, -0.004, -0.014, -0.010),
}

with st.sidebar:
    st.header('Machine and tooling')
    stationary = st.text_input('Stationary machine', 'Compressor')
    movable = st.text_input('Movable machine', 'Turbine')
    mounting = st.selectbox('Indicator mounted on', ['Movable', 'Stationary'])
    bore_method = st.selectbox('Bore measurement surface', ['Inside diameter (ID)', 'Outside diameter (OD)'])
    st.header('Geometry (in)')
    spacing = st.number_input('Machine spacing', min_value=0.001, value=39.623, format='%.4f')
    overhang = st.number_input('Movable unit overhang', min_value=0.001, value=34.906, format='%.4f')
    span = st.number_input('Movable unit foot span', min_value=0.001, value=122.0, format='%.4f')
    diameter = st.number_input('Measured face diameter', min_value=0.001, value=14.0, format='%.4f')
    sag = st.number_input('Vertical bore indicator sag (in)', value=0.0, format='%.5f')
    st.header('Model conventions (advanced)')
    st.caption('These are manual engineering choices, not automatically inferred from tooling.')
    bore_sign = st.selectbox('Vertical bore sign', [1, -1], format_func=lambda x: '+1' if x == 1 else '-1')
    face_sign = st.selectbox('Vertical face sign', [1, -1], format_func=lambda x: '+1' if x == 1 else '-1')
    horizontal_sign = st.selectbox('Horizontal bore sign', [1, -1], format_func=lambda x: '+1' if x == 1 else '-1')
    horizontal_face_sign = st.selectbox('Horizontal face sign', [1, -1], format_func=lambda x: '+1' if x == 1 else '-1')
    closure_tol = st.number_input('Four-position closure warning threshold (in)', min_value=0.0, value=0.002, format='%.4f')

st.info('Machine spacing, mounting, and ID/OD are captured for reporting, but the prototype does not yet implement all corresponding OEM geometry/sign branches. The active model uses overhang and span from the face measurement plane. Review the selected conventions before interpreting outputs.')

def read_grid(label, defaults, key):
    st.subheader(label)
    a, b = st.columns(2)
    with a:
        top = st.number_input("12 o'clock", value=defaults.top, format='%.5f', key=key+'top')
        left = st.number_input("9 o'clock", value=defaults.left, format='%.5f', key=key+'left')
    with b:
        right = st.number_input("3 o'clock", value=defaults.right, format='%.5f', key=key+'right')
        bottom = st.number_input("6 o'clock", value=defaults.bottom, format='%.5f', key=key+'bottom')
    return Readings(top, right, bottom, left)

st.header('1. Required offsets and field readings (inches)')
t1, t2 = st.tabs(['Required alignment targets', 'Measured field readings'])
with t1:
    c1, c2 = st.columns(2)
    with c1: target_bore = read_grid('Target bore', example['target_bore'], 'tb')
    with c2: target_face = read_grid('Target face', example['target_face'], 'tf')
    c3, c4 = st.columns(2)
    with c3: bore_tol = st.number_input('Bore bottom tolerance (in)', min_value=0.0, value=0.005, format='%.4f')
    with c4: face_tol = st.number_input('Face bottom tolerance (in)', min_value=0.0, value=0.002, format='%.4f')
with t2:
    c1, c2 = st.columns(2)
    with c1: actual_bore = read_grid('Measured bore', example['actual_bore'], 'ab')
    with c2: actual_face = read_grid('Measured face', example['actual_face'], 'af')

st.header('2. Measurement quality checks')
valid_closure = True
for name, r in [('Target bore', target_bore), ('Target face', target_face), ('Measured bore', actual_bore), ('Measured face', actual_face)]:
    err = r.closure()
    if abs(err) > closure_tol:
        st.error(f'{name}: closure = {err:+.5f} in, exceeds {closure_tol:.5f} in.')
        valid_closure = False
    else:
        st.success(f'{name}: closure = {err:+.5f} in')

st.header('3. Required machinery movement')
try:
    result = calculate(Geometry(spacing, overhang, span, diameter), target_bore, target_face,
                       actual_bore, actual_face, sag, bore_sign, face_sign,
                       horizontal_sign, horizontal_face_sign)
    v1, v2, h1, h2 = st.columns(4)
    for col, label, value, axis in [
        (v1, 'Near foot vertical', result.near_vertical, 'vertical'),
        (v2, 'Far foot vertical', result.far_vertical, 'vertical'),
        (h1, 'Near foot horizontal', result.near_horizontal, 'horizontal'),
        (h2, 'Far foot horizontal', result.far_horizontal, 'horizontal'),
    ]:
        with col:
            st.metric(label, f'{value:+.4f} in')
            st.write(f'**{movement_text(value, axis)}:** {abs(value):.4f} in')
    if not valid_closure:
        st.error('Inconsistent indicator readings: corrections shown for diagnosis only.')
    if abs(result.bore_vertical_delta) <= bore_tol and abs(result.face_vertical_delta) <= face_tol:
        st.info('Vertical bore/face bottom differences are within the entered tolerances. Confirm other OEM acceptance criteria.')
    with st.expander('Calculation details'):
        st.write('Measured minus target bore TIR (vertical, sag-corrected):', f'{result.bore_vertical_delta:+.5f} in')
        st.write('Measured minus target face TIR (vertical):', f'{result.face_vertical_delta:+.5f} in')
        st.write('Measured minus target bore TIR (horizontal, 3 minus 9):', f'{result.bore_horizontal_delta:+.5f} in')
        st.write('Measured minus target face TIR (horizontal, 3 minus 9):', f'{result.face_horizontal_delta:+.5f} in')
        st.latex(r'C_{foot}=s_b\frac{\Delta B}{2}+s_f\frac{\Delta F}{D}L_{foot}')
        st.write('Near-foot L = overhang; far-foot L = overhang + span. Direction labels are conditional on selected sign convention.')
    report = {
        'timestamp': datetime.now().isoformat(timespec='seconds'), 'unit': 'inch',
        'stationary': stationary, 'movable': movable, 'mounting': mounting,
        'bore_method': bore_method, 'geometry': asdict(Geometry(spacing, overhang, span, diameter)),
        'sag': sag, 'tolerances': {'bore': bore_tol, 'face': face_tol, 'closure': closure_tol},
        'readings': {k: asdict(v) for k, v in {
            'target_bore': target_bore, 'target_face': target_face,
            'measured_bore': actual_bore, 'measured_face': actual_face}.items()},
        'conventions': {'bore_sign': bore_sign, 'face_sign': face_sign,
                        'horizontal_sign': horizontal_sign, 'horizontal_face_sign': horizontal_face_sign},
        'result': asdict(result), 'closure_passed': valid_closure,
        'status': 'UNVALIDATED ENGINEERING PROTOTYPE; NOT FOR LIVE MOVEMENT',
    }
    st.download_button('Download calculation report (JSON)', json.dumps(report, indent=2),
                       file_name='alignment_report.json', mime='application/json')
except ValueError as exc:
    st.error(str(exc))

st.divider()
st.caption('Reference example from the supplied software screenshot: near/far vertical -0.096/-0.183 in; near/far horizontal -0.030/-0.083 in. Those values are validation targets, not guaranteed outputs of this uncalibrated model.')
