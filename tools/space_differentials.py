#!/usr/bin/env python3
"""Insert a thin space (\\,) before differentials \\dd that multiply something.

    \\rho \\vb{v} \\dd x   ->  \\rho \\vb{v}\\, \\dd x
    \\dd x\\ \\dd y        ->  \\dd x\\, \\dd y

Left alone: \\dd at the start of a group or after an operator/relation
(\\frac{\\dd u}{\\dd t}, = \\dd E, - \\dd p, / \\dd t) and \\dd right after an
integral sign and its limits (\\int_0^\\pi \\dd\\theta).

Only the space directly before \\dd is handled. Spacing between the other
factors of a product (\\rho\\, \\vb{v}) is left to a manual pass over the diff.

Usage: python3 tools/space_differentials.py FILE.qmd [...]
"""
import re
import sys

# Commands after which \dd is not multiplying anything.
NON_FACTOR = {
    "int", "iint", "iiint", "oint", "limits", "sum", "prod",
    "cdot", "times", "quad", "qquad", "left", "big", "Big", "bigg", "Bigg",
    "bigl", "Bigl", "biggl", "Biggl", "to", "rightarrow", "Rightarrow",
    "longrightarrow", "Longrightarrow", "equiv", "approx", "sim", "simeq",
    "propto", "le", "ge", "leq", "geq", "ll", "gg", "neq", "pm", "mp",
    "partial", "nabla", "dd", "frac", "tfrac", "dfrac", "boxed", "displaystyle",
    "Leftrightarrow", "iff", "implies", "in", "wedge", "mathrm", "mathbf",
    "text", "operatorname", "begin", "end", "\\",
}
# Characters after which \dd is not multiplying anything.
NON_FACTOR_CHARS = set("{([=+-*/<>,&^_;:!$") | {"\n", ""}

GROUP = r"(?:\{(?:[^{}]|\{[^{}]*\})*\}|\\[A-Za-z]+|[^\s{}\\])"
INTEGRAL_END = re.compile(
    r"\\[io]*int(?:\\limits)?\s*(?:_\s*" + GROUP + r")?\s*(?:\^\s*" + GROUP
    + r")?\s*$|\\[io]*int(?:\\limits)?\s*\^\s*" + GROUP + r"\s*_\s*" + GROUP + r"\s*$"
)
DD = re.compile(r"(\\ |\\,|\s)*\\dd(?![A-Za-z])")


def is_factor_end(before):
    """True if the text right before a \\dd ends with a factor."""
    if INTEGRAL_END.search(before):
        return False
    if re.search(r"\\(begin|end)\{[^{}]*\}$", before):
        return False
    if before.endswith("|") and before.count("|") % 2 == 1:
        return False  # opening an absolute value: |\dd T / \dd z|
    m = re.search(r"\\([A-Za-z]+)\*?$", before)
    if m:
        return m.group(1) not in NON_FACTOR
    if before.endswith("\\\\"):
        return False
    return before[-1:] not in NON_FACTOR_CHARS


def fix_math(tex):
    out, pos = [], 0
    for m in DD.finditer(tex):
        lead = m.group(0)[: -len("\\dd")]
        before = tex[: m.start()]
        out.append(tex[pos : m.start()])
        if "\\," in lead:
            out.append(lead)  # already spaced
        elif is_factor_end(before.rstrip()):
            # Pandoc's Typst writer glues a bare letter subscript to the
            # space (_x\, -> _xthin, an unknown variable); {} separates them.
            guard = " {}" if re.search(r"[_^][A-Za-z]$", before.rstrip()) else ""
            # keep a line break if there was one
            out.append(guard + ("\\,\n" if "\n" in lead else "\\, "))
        else:
            out.append(lead.replace("\\ ", " "))
        out.append("\\dd")
        pos = m.end()
    out.append(tex[pos:])
    return "".join(out)


MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]+\$", re.S)
FENCE = re.compile(r"^```.*?^```", re.S | re.M)


def fix_text(text):
    pieces, pos = [], 0
    for f in FENCE.finditer(text):
        pieces.append(MATH.sub(lambda m: fix_math(m.group(0)), text[pos : f.start()]))
        pieces.append(f.group(0))
        pos = f.end()
    pieces.append(MATH.sub(lambda m: fix_math(m.group(0)), text[pos:]))
    return "".join(pieces)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path) as fh:
            old = fh.read()
        new = fix_text(old)
        if new != old:
            with open(path, "w") as fh:
                fh.write(new)
            print(f"updated {path}")
