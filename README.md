# Field Alignment Assistant

A runnable Python/Streamlit prototype for dial bore-and-face shaft alignment, with **inches as the default and only calculation unit**.

## Install and run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Run automated engine tests:

```bash
python -m unittest discover -s tests -v
```

## Project structure

- `app.py`: interactive Streamlit field-input screen, checks, results, JSON export.
- `alignment_app/engine.py`: pure-Python geometry and calculation engine.
- `tests/test_engine.py`: calculation/validation unit tests.
- `requirements.txt`: dependency list.

## Critical limitations

**NOT VALIDATED FOR LIVE MACHINERY MOVEMENT.** The prototype uses an explicit configurable rigid-body model: bore TIR / 2 for offset and face TIR / measured face diameter for slope. It does not yet independently establish the OEM tooling signs, the exact face measurement plane, inside/outside bore polarity, mounting-specific conventions, or thermal-growth interpretation. The UI captures mounting and ID/OD but does not silently change the formula for them. Machine spacing is recorded, not used in this assumed datum geometry.

For the screenshot, the original application reports vertical near/far -0.096/-0.183 in and horizontal near/far -0.030/-0.083 in. **These are reference values, not asserted matches**. The prototype's outputs can differ. Do not tune signs or factors just to fit one screenshot. Confirm with the OEM sheet 11/11A procedure, additional independent test cases, and field engineering approval before authorizing movement.

Measurement closure check: `12 + 6 - 3 - 9`, with editable threshold. Closure is a diagnostic check, not a guarantee of measurement quality. A negative vertical correction is labeled shim removal only under the chosen sign convention and when physically permissible. A horizontal positive correction is labeled toward 3 o'clock only under the chosen coordinate convention.

Before deployment add: verified mounting/ID/OD branches; explicit measurement-plane dimensioning; cold targets and thermal growth verification; unit tests against multiple OEM examples; sag conventions; foot-specific soft-foot and shim-stack constraints; documented site safety procedure; approval and revision control.
