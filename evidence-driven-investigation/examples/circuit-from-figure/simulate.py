"""Time-step simulation of the same supply: an independent route to the numbers.

    python simulate.py VAB_RMS FREQ_HZ C_FARAD RL_OHM

Diodes are ideal switches with a constant 0.7 V drop; the source and the
windings have no resistance. Between conduction intervals the capacitor
discharges exponentially through RL (no linear-ripple approximation).
Measures the last 5 of 40 cycles.
"""

import math
import sys

VD = 0.7
STEPS = 4000  # per cycle

vab, f, c, rl = (float(x) for x in sys.argv[1:5])
vp_half = vab / 2 * math.sqrt(2)
dt = 1 / (f * STEPS)
decay = math.exp(-dt / (rl * c))
vo = 0.0
vmax, vmin, isum, n, piv = -1e9, 1e9, 0.0, 0, 0.0
for k in range(40 * STEPS):
    va = vp_half * math.sin(2 * math.pi * f * k * dt)   # terminal a relative to the tap c
    vb = -va                                            # terminal b relative to the tap c
    vo = max(vo * decay, va - VD, vb - VD)
    if k >= 35 * STEPS:
        vmax, vmin = max(vmax, vo), min(vmin, vo)
        isum += vo / rl
        n += 1
        piv = max(piv, vo - va, vo - vb)                # reverse voltage across D1 and D2
print(f"V_peak_out = {vmax:.3f} V")
print(f"I_load (average) = {isum / n * 1000:.2f} mA")
print(f"Vr_pp = {vmax - vmin:.4f} V")
print(f"PIV (max reverse voltage) = {piv:.2f} V")
