#!/usr/bin/env python3
"""Figures of Chapter 4 (The Euler equation).

Usage: python3 figures-src/euler-equation/make-figures.py   (from the notes/ directory)

figures/euler-equation/pressure-gradient.svg was drawn by hand and is not generated here.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from svgkit import *  # noqa: E402,F403

OUT = Path(__file__).resolve().parent.parent.parent / "figures" / "euler-equation"

# Oblique projection: y to the right, z up, x towards the viewer (down and to the left).
O = (250, 262)


def proj(x, y, z):
    return (O[0] + y - 0.55 * x, O[1] - z + 0.42 * x)


def cauchy_tetrahedron():
    s = Svg(560, 420, "Cauchy's tetrahedron",
            "A small tetrahedron with one vertex at the origin O and three edges along the x, "
            "y, and z axes. Its three back faces lie in the coordinate planes; their outward "
            "normals point along minus x-hat, minus y-hat, and minus z-hat, and their areas are "
            "A_x, A_y, and A_z. The fourth, slanted face, shaded and facing the viewer, has area "
            "A and outward unit normal n-hat. The force per unit area acting on the slanted "
            "face, t(n-hat), is drawn in blue and is in general not parallel to n-hat.", "cauchy")
    a, b, c = 200, 230, 190  # intercepts on the x, y, z axes
    X, Y, Z = proj(a, 0, 0), proj(0, b, 0), proj(0, 0, c)

    # Axes beyond the tetrahedron (solid), with the hidden edges from O dashed.
    for P, far, lab, dxy in ((X, proj(a + 110, 0, 0), "x", (-24, 4)),
                             (Y, proj(0, b + 55, 0), "y", (6, 22)),
                             (Z, proj(0, 0, c + 45), "z", (10, 8))):
        s.line(*O, *P, w=1.5, dash="6 5")
        s.line(*P, *far, w=1.5, head=True)
        s.text(far[0] + dxy[0], far[1] + dxy[1], lab)
    s.text(O[0] + 6, O[1] + 22, "O")

    # Outward normals of the hidden coordinate faces, drawn from a point on each face
    # (dashed: they point away from the viewer, behind the slanted face).
    for pt, d, lab, off in (((0, 0.2 * b, 0.62 * c), (-80, 0, 0), "−x̂", (6, -4)),
                            ((a / 3, 0, c / 3), (0, -95, 0), "−ŷ", (-36, -10)),
                            ((a / 3, b / 3, 0), (0, 0, -95), "−ẑ", (10, 0))):
        p0 = proj(*pt)
        p1 = proj(pt[0] + d[0], pt[1] + d[1], pt[2] + d[2])
        s.circle(*p0, 3, fill="#000", w=0)
        s.line(*p0, *p1, w=1.6, head=True, dash="5 4")
        s.text(p1[0] + off[0], p1[1] + off[1], lab, bold=True, italic=False)

    # Slanted face.
    s.poly([X, Y, Z], w=2.2, fill="rgba(31,79,191,0.10)", closed=True)
    n = (1 / a, 1 / b, 1 / c)
    nn = math.sqrt(sum(v * v for v in n))
    n = tuple(v / nn for v in n)
    cen = (a / 3, b / 3, c / 3)
    p0 = proj(*cen)
    L = 130
    s.circle(*p0, 3.5, fill="#000", w=0)
    p1 = proj(*(cv + L * nv for cv, nv in zip(cen, n)))
    s.line(*p0, *p1, w=2, head=True)
    s.text(p1[0] - 26, p1[1] - 4, "n̂", bold=True, italic=False, size=22)
    t = (-20, 120, 60)  # internal force per unit area on the slanted face: not along n-hat
    p2 = proj(*(cv + tv for cv, tv in zip(cen, t)))
    s.line(*p0, *p2, BLUE, w=2.4, head=True)
    s.text(p2[0] + 8, p2[1] + 4, "t", bold=True, fill=BLUE, size=20)
    s.text(p2[0] + 20, p2[1] + 4, "(", italic=False, fill=BLUE, size=20)
    s.text(p2[0] + 27, p2[1] + 4, "n̂", bold=True, fill=BLUE, size=20)
    s.text(p2[0] + 40, p2[1] + 4, ")", italic=False, fill=BLUE, size=20)
    s.text(214, 186, "A", size=22)
    s.save(OUT / "cauchy-tetrahedron.svg")


if __name__ == "__main__":
    cauchy_tetrahedron()
