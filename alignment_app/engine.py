"""Bore/face alignment geometry. Units: inches throughout.

The model is an explicit, configurable rigid-body convention, NOT a validated
replacement for the OEM movement calculator. Verify signs against site procedure.
"""
from dataclasses import dataclass
from math import isfinite

CLOCKS = ('12', '3', '6', '9')

@dataclass(frozen=True)
class Readings:
    top: float
    right: float
    bottom: float
    left: float

    def closure(self):
        return (self.top + self.bottom) - (self.left + self.right)

    def vertical(self):
        return self.bottom - self.top

    def horizontal(self):
        return self.right - self.left

@dataclass(frozen=True)
class Geometry:
    spacing: float
    overhang: float
    span: float
    face_diameter: float

    def validate(self):
        vals = (self.spacing, self.overhang, self.span, self.face_diameter)
        if not all(isfinite(v) for v in vals) or min(vals) <= 0:
            raise ValueError('All dimensions must be finite and greater than zero.')

@dataclass(frozen=True)
class Result:
    near_vertical: float
    far_vertical: float
    near_horizontal: float
    far_horizontal: float
    bore_vertical_delta: float
    face_vertical_delta: float
    bore_horizontal_delta: float
    face_horizontal_delta: float


def calculate(geometry, target_bore, target_face, measured_bore, measured_face,
              sag=0.0, bore_sign=1, face_sign=1, horizontal_sign=1,
              horizontal_face_sign=1, sag_axis='vertical'):
    """Compute signed feet corrections from measured-minus-target TIR.

    Assumptions: 12/6 and 3/9 readings use same signed indicator convention;
    bore TIR is twice shaft offset; face TIR/diameter is angular slope;
    face measurement plane is the zero-distance datum, with near foot at
    overhang and far foot at overhang+span. Horizontal movement positive is
    toward 3 o'clock by default. Sag is subtracted from vertical bore TIR.
    These conventions MUST be calibrated against the specific tooling setup.
    """
    geometry.validate()
    if not isfinite(sag):
        raise ValueError('Sag must be finite.')
    for r in (target_bore, target_face, measured_bore, measured_face):
        if not all(isfinite(v) for v in (r.top, r.right, r.bottom, r.left)):
            raise ValueError('All readings must be finite.')
    bv = measured_bore.vertical() - target_bore.vertical()
    fv = measured_face.vertical() - target_face.vertical()
    bh = measured_bore.horizontal() - target_bore.horizontal()
    fh = measured_face.horizontal() - target_face.horizontal()
    if sag_axis == 'vertical':
        bv -= sag
    else:
        raise ValueError('Unsupported sag axis.')
    def feet(bore, face, bsign, fsign):
        offset = bsign * bore / 2.0
        slope = fsign * face / geometry.face_diameter
        return (offset + slope * geometry.overhang,
                offset + slope * (geometry.overhang + geometry.span))
    nv, ffv = feet(bv, fv, bore_sign, face_sign)
    nh, ffh = feet(bh, fh, horizontal_sign, horizontal_face_sign)
    return Result(nv, ffv, nh, ffh, bv, fv, bh, fh)


def movement_text(value, axis):
    if abs(value) < 0.0000005:
        return 'NO CHANGE'
    if axis == 'vertical':
        return 'ADD SHIMS' if value > 0 else 'REMOVE SHIMS'
    return 'PUSH TOWARD 3 O\'CLOCK' if value > 0 else 'PUSH TOWARD 9 O\'CLOCK'
