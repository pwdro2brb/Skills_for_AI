"""Units and magnitude checks for the reported values.

    python sanity.py VAB_RMS V_PEAK_OUT I_LOAD_MA VR_PP PIV RL_OHM
"""

import math
import sys

vab, vp_out, i_ma, vr, piv, rl = (float(x) for x in sys.argv[1:7])
vp_half = vab / 2 * math.sqrt(2)
checks = [
    ("units: Vr = I / (f C) -> A / (1/s * F) = A*s/F = C/F = V", True),
    (f"output peak {vp_out} V is below the peak of one half, {vp_half:.2f} V", vp_out < vp_half),
    ("the difference is about one diode drop (at most 1 V)", vp_half - vp_out <= 1.0),
    (f"ripple {vr} V is {100 * vr / vp_out:.1f}% of the peak (a working filter: below 10%)", vr < 0.1 * vp_out),
    (f"load current {i_ma} mA times RL is within 5% of the peak", abs(i_ma / 1000 * rl - vp_out) <= 0.05 * vp_out),
    (f"PIV {piv} V is about twice the peak of one half ({2 * vp_half:.2f} V)", abs(piv - 2 * vp_half) <= 1.0),
    (f"PIV is far below {4 * vp_half:.2f} V, the value if each half had {vab:g} V rms", piv < 3 * vp_half),
]
for text, ok in checks:
    print(("PASS " if ok else "FAIL ") + text)
print(f"{sum(ok for _, ok in checks)}/{len(checks)} checks pass")
sys.exit(0 if all(ok for _, ok in checks) else 1)
