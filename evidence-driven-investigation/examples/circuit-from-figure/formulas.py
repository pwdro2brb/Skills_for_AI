"""Hand formulas for the center-tapped full-wave supply in schematic.svg.

    python formulas.py VAB_RMS FREQ_HZ C_FARAD RL_OHM

Constant 0.7 V drop per conducting diode; capacitor-filter ripple
approximation Vr = I_load / (f_ripple * C), with f_ripple = 2 * f for full wave.
"""

import math
import sys

VD = 0.7

vab, f, c, rl = (float(x) for x in sys.argv[1:5])
v_half_rms = vab / 2  # ASSUMPTION A-0001: the label spans a-b, so each half has half of it
vp_half = v_half_rms * math.sqrt(2)
vp_out = vp_half - VD
i_load = vp_out / rl
vr_pp = i_load / (2 * f * c)
piv = 2 * vp_half - VD
print(f"each half: {v_half_rms:.2f} V rms, peak {vp_half:.3f} V")
print(f"V_peak_out = {vp_out:.3f} V")
print(f"I_load = {i_load * 1000:.2f} mA")
print(f"Vr_pp = {vr_pp:.4f} V (ripple at {2 * f:g} Hz)")
print(f"PIV = {piv:.2f} V")
