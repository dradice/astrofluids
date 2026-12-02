"""Density of a pressureless fluid element falling radially from rest at infinity (Ch. 5).

From @eq-lagrange-ff-rhot and @eq-lagrange-ff-radius, with
t_ff = 2 r0^{3/2} / (3 sqrt(2GM)) the time at which the element reaches r = 0,
    rho / rho0 = 1 / (1 - t/t_ff),    r / r0 = (1 - t/t_ff)^{2/3}.
The top axis marks r / r0, to show that rho / rho0 = (r0 / r)^{3/2}.

Regenerates figures/eulerian-lagrangian/free-fall-density.svg:
    python3 figures-src/eulerian-lagrangian/free-fall-density.py
"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "figures" / "eulerian-lagrangian" / "free-fall-density.svg"

plt.rcParams.update({
    "svg.fonttype": "none",
    "font.size": 14,
    "axes.spines.right": False,
})

TOP = 10.0
tau = np.linspace(0, 1 - 1 / (TOP * 1.05), 600)   # t / t_ff
rho = 1 / (1 - tau)

fig, ax = plt.subplots(figsize=(7, 4.6))
ax.plot(tau, rho, color="#0072B2", lw=2.2)
ax.axvline(1, color="#555555", lw=1.2, ls="--")
ax.axhline(1, color="#999999", lw=0.8, ls=":")
ax.text(0.985, 2.6, "fluid element\nreaches r = 0", ha="right", va="center", fontsize=13)
ax.set_xlim(0, 1.05)
ax.set_ylim(0, TOP)
ax.set_xlabel("t / t_ff", fontstyle="italic")
ax.set_ylabel("ρ / ρ_0", fontstyle="italic")

# Top axis: position of the fluid element at the same times.
top = ax.twiny()
top.set_xlim(ax.get_xlim())
r_ticks = np.array([1.0, 0.8, 0.6, 0.4, 0.2, 0.0])
top.set_xticks(1 - r_ticks**1.5)
top.set_xticklabels([f"{r:g}" for r in r_ticks])
top.set_xlabel("r / r_0", fontstyle="italic")
top.spines["right"].set_visible(False)

fig.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, facecolor="white")
# Subscripts without mathtext: turn "_ab" inside <text> elements into SVG subscripts.
svg = OUT.read_text()
svg = re.sub(r"(<text[^>]*>)([^<]*)(</text>)",
             lambda m: m.group(1) + re.sub(r"_([A-Za-z0-9]+)",
                                           r'<tspan baseline-shift="sub" font-size="75%" font-style="normal">\1</tspan>',
                                           m.group(2)) + m.group(3), svg)
OUT.write_text(svg)
print(f"wrote {OUT}")
