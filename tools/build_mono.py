"""Build Katagami Mono masters from the Katagami Sans masters.

Katagami Sans -> Katagami Mono:
  1. the disambiguation alternates become the default (serif I, tailed l, flagged 1)
  2. a Bold master is interpolated, so the mono runs Thin..Bold
  3. every glyph is fitted into a 1280-unit cell (0.625 em): letters move
     toward even ink widths with stems held, wide ones fill most of the cell,
     f t r j J stretch their arms around a fixed stem, the rest is centred
  4. dotless i is redrawn with a flag and a foot slab; l and dotless j get a
     flag; zero gets a centre bar. Greek and Cyrillic are fitted by the same
     rules as Latin, their rounds and wide letters with the Latin ones
  5. box drawing and block elements are drawn on the cell grid, and so are
     Braille patterns and the status symbols terminal agents print
  6. composites re-seated; kerning dropped; ď, ľ, ť and Ľ, fitted whole,
     are set again from their fitted letter and caron
  7. Katagami Sans's OpenType features (all of Inter's, plus small capitals) with
     capital spacing left out, and code ligatures as an opt-in dlig: each
     character keeps its cell and the last one draws the symbol across them
After fontmake, `python tools/build_mono.py --finish <ttf>` empties the
lookups that would set two characters as one glyph (Inter's arrows), so
every character stays one cell wide.
Every fitting decision is made once, on the Regular master.

`python tools/build_mono.py --italic` builds Katagami Mono Italic the same way
from Katagami Sans Italic's masters. They are stood upright first, fitted as
above, and compared with the roman fitted the same way: a glyph whose design
differs takes the roman's (`romanize`), so the Italic is the roman slanted.
Then they are slanted again; box drawing, blocks, Braille and the agent
symbols are drawn after that, upright, so they still join from cell to cell.
"""

from __future__ import annotations

import copy
import json
import math
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import ufoLib2
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from ufoLib2.objects import Component, Contour, Glyph, Point

sys.path.insert(0, str(Path(__file__).parent))
from kerf_build.boxdraw import draw_box_glyphs  # noqa: E402
from kerf_build.terminal import draw_terminal_glyphs  # noqa: E402
from kerf_build.fontops import (  # noqa: E402
    FILTERS_KEY, ITALIC_MATCH, ROOT, assign_categories, combining_double_acute, composites_to_flatten, decompose, design_distances, dot_size,
    dotted_circle_anchors, draw_dotted_circle, erase_open_corners, italic_style, masters_dir, patch_disambiguation, promote_alternates, reflow_composites, romanize,
    set_names, shear, slant_tangent, snapshot,
)
from kerf_build.outline import XMap, embolden_x, inside_out, polygon_area, straighten_runs  # noqa: E402
from kerf_build.profiles import SANS as SANS_PROFILE  # noqa: E402
from build_sans import SWAPPED_LABELS, _flat, keeps_shape, small_caps  # noqa: E402
from kerf_build.missing import complete_anchors, patch_ccmp, unseat_marks  # noqa: E402
from fontTools.pens.recordingPen import DecomposingRecordingPen  # noqa: E402

FAMILY = "Katagami Mono"
SANS = masters_dir("sans")  # sources/sans, where Katagami Sans's masters are committed
OUT = ROOT / "build" / "mono"
SANS_ITALIC = masters_dir("sans", italic=True)
OUT_ITALIC = ROOT / "build" / "mono-italic"
FEATURES = ROOT / "vendor" / "inter" / "src" / "features"
# A glyph fitted to the cell takes back part of the stem weight its narrowing removed. Where that fuses
# its parts or closes a counter at Bold, or at a weight on the way (Ⅷ, ‰, the breathing of Ἂ, Θ's bar,
# the letter inside Ⓦ), it takes back this much less, the first share that keeps Regular's shape.
BOLD_WEIGHT = (0.75, 0.5, 0.25, 0.0)
# The Roman numerals set from several letters (Ⅱ to Ⅳ, Ⅵ to Ⅸ, Ⅺ and Ⅻ) all take back this share of it at
# Bold, the share Ⅳ and Ⅵ need, so no numeral is darker than the next.
NUMERALS, NUMERAL_WEIGHT = {0x2161, 0x2162, 0x2163, 0x2165, 0x2166, 0x2167, 0x2168, 0x216A, 0x216B}, 0.25
# Katagami Sans's promotions Mono gives back: it keeps Inter's G, without a spur, as it has since
# 0.1, and cv10 sets the spur (SPEC.md, Katagami Mono)
SANS_ONLY = ("cv10-g-spur.fea",)

# what Katagami Sans's masters are made from; masters older than any of these are stale
SANS_SOURCES = [ROOT / "tools" / "build_sans.py", *(ROOT / "tools" / "kerf_build" / f"{name}.py" for name in ("fontops", "outline", "missing", "profiles"))]


def require_sans(italic: bool) -> None:
    """Stop unless Katagami Sans's masters are in their folder and newer than the code that makes them."""
    for space in [SANS / "KatagamiSans.designspace"] + ([SANS_ITALIC / "KatagamiSans-Italic.designspace"] if italic else []):
        target = "sans-italic" if space.parent == SANS_ITALIC else "sans-roman"
        if not space.exists():
            sys.exit(f"{space.relative_to(ROOT)} is missing. Katagami Mono is fitted from Katagami Sans's masters, so run tools/build.sh {target} first.")
        newer = [p.relative_to(ROOT).as_posix() for p in SANS_SOURCES if p.stat().st_mtime > space.stat().st_mtime]
        if newer and not os.environ.get("MONO_STALE_SANS"):
            sys.exit(f"{space.relative_to(ROOT)} is older than {', '.join(newer)}. Run tools/build.sh {target} first, "
                     "or set MONO_STALE_SANS=1 to fit Mono from the masters as they are.")


CELL = 1280  # 0.625 em: Katagami's x-height sits at 0.87 of the cell, as Berkeley Mono's does at 0.6 em
MAX_INK = {"upper": 0.76, "lower": 0.72, "other": 0.76}  # share of the cell, for symbols
# A monospace reads evenly when its letters fill the cell evenly (Berkeley
# Mono: n 0.70, o 0.75, H 0.74, O 0.79 of the cell). Letters move toward
# these ink widths, keeping KEEP_NATURAL of their own width so the alphabet
# does not turn uniform.
TARGET = {"lower": 0.69, "lower_round": 0.74, "upper": 0.70, "upper_round": 0.75, "figure": 0.72}
# no master's ink may pass these shares of the cell (Bold is wider than Regular)
FILL_MAX = {"wide": 0.96, "other": 0.92}
# Greek and Cyrillic letters are fitted by the same rules: their round letters
# with the Latin rounds, their wide letters with m and w, iota with i.
ROUND_LOWER = set("ocebdpqgas") | set("οσςθαδεϑ") | set("оеэєсбзё")
ROUND_UPPER = set("OQCGDS") | set("ΟΘΩϴ") | set("ОСЭЄЗ")
# wide letters fill most of the cell instead of being squeezed (Berkeley: m 0.84, w 0.97)
WIDE = {"m": 0.84, "w": 0.94, "M": 0.82, "W": 0.94, "æ": 0.88, "œ": 0.88, "Æ": 0.88, "Œ": 0.88,
        "ψ": 0.84, "ω": 0.86, "φ": 0.80, "Ψ": 0.86, "Φ": 0.84,
        "ж": 0.94, "ш": 0.86, "щ": 0.90, "ю": 0.88, "ы": 0.88, "љ": 0.90, "њ": 0.90, "ф": 0.84, "м": 0.84,
        "Ж": 0.94, "Ш": 0.86, "Щ": 0.90, "Ю": 0.88, "Ы": 0.88, "Љ": 0.90, "Њ": 0.90, "Ф": 0.84}
KEEP_NATURAL = 0.25
NATURAL = set("iljIJ1ıȷ") | set("ιΙ")  # narrow by identity; J and dotless j get arms instead
# f, t, r, dotless j and J keep their stem and stretch only what lies left and
# right of it, so arms and crossbars reach into the cell like Berkeley Mono's.
# (share of the cell, height of the stem slice as a share of x-height or cap,
# and for f the length of the crossbar left of the stem as a share of the cell,
# the same at every weight)
ARMS = {"f": (0.70, 0.3, 0.18), "t": (0.68, 0.3), "r": (0.58, 0.3), "ȷ": (0.54, 0.5), "J": (0.64, 0.6)}
# Wide glyphs keep only part of the stem compensation. The stems thin, which
# is how a monospace m finds room for its counters.
COMP_FLOOR = 0.45

MASTER_STYLES = {"Thin": (100, 100), "Regular": (400, 400), "Bold": (700, 740)}
INSTANCES = ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold"]
WEIGHT_MAP = [(100, 100), (200, 200), (300, 300), (400, 400), (500, 500), (600, 620), (700, 740)]

# v0.1 coverage: Latin, punctuation, currency, arrows, maths, technical, box drawing, shapes.
# (characters, the symbol drawn across their cells, how it is stretched)
LIGATURES = [
    (("equal", "equal", "equal"), "equal", "bars"),
    (("exclam", "equal", "equal"), "notequal", "bars"),
    (("hyphen", "greater"), "rightArrow", "right"),
    (("less", "hyphen"), "leftArrow", "left"),
    (("equal", "greater"), "rightDoubleArrow", "right"),
    (("exclam", "equal"), "notequal", "bars"),
    (("equal", "equal"), "equal", "bars"),
    (("greater", "equal"), "greaterequal", "centre"),
    (("less", "equal"), "lessequal", "centre"),
]
SPACER = "kerf.spacer"


def interpolate_bold(italic: bool, out: Path, sans: Path | None = None) -> Path:
    """Katagami Sans at design weight 740, as a UFO with the masters' point structure, in `out`,
    from the masters in `sans` (Sans's own masters folder unless given)."""
    sans = sans or (SANS_ITALIC if italic else SANS)
    src = sans / ("KatagamiSans-Italic.designspace" if italic else "KatagamiSans.designspace")
    done = subprocess.run(
        [sys.executable, "-m", "fontmake", "-m", str(src),
         "-i", f"Katagami Sans {'Bold Italic' if italic else 'Bold'}", "-o", "ufo", "--output-dir", str(out)],
        capture_output=True, text=True,
    )
    if done.returncode:
        sys.stderr.write(done.stdout + done.stderr)
        sys.exit(f"fontmake could not interpolate Katagami Sans Bold from {src}.")
    return next(out.glob("*Bold Italic.ufo" if italic else "*Bold.ufo"))


def mono_features(sans_features: str, glyphs) -> str:
    """Katagami Sans's features for the mono: capital spacing out, code ligatures in.

    Inter's calt turns = after ! into its case form, so each character in a
    rule also matches its .case glyph.
    """
    text = re.sub(r"feature cpsp \{.*?\} cpsp;", "", sans_features, flags=re.S)
    forms = lambda c: f"[{c} {c}.case]" if f"{c}.case" in glyphs else c  # noqa: E731
    rules, finals = [], []
    for chars, _, _ in LIGATURES:
        name = "_".join(chars)
        finals.append(f"lookup kerfCode_{name} {{\n  sub {forms(chars[-1])} by {name}.code;\n}} kerfCode_{name};")
        marked = " ".join(f"{forms(c)}' lookup kerfSpacer" for c in chars[:-1])
        rules.append(f"    sub {marked} {forms(chars[-1])}' lookup kerfCode_{name};")
    firsts = sorted({g for chars, _, _ in LIGATURES for c in chars[:-1] for g in (c, f"{c}.case") if g in glyphs})
    return text + f"""

# Code ligatures (opt in with dlig). Every character keeps its cell: the
# leading ones become an empty cell and the last draws the symbol across all
# of them, so columns stay aligned. Longer sequences are tried first.
lookup kerfSpacer {{
  sub [{" ".join(firsts)}] by {SPACER};
}} kerfSpacer;
{chr(10).join(finals)}
feature dlig {{
  lookup kerfCode {{
{chr(10).join(rules)}
  }} kerfCode;
}} dlig;
"""


def code_ligatures(font) -> None:
    """Draw each ligature from the mono's own symbol, across its cells.

    The glyph sits in the last cell and reaches left over the others: arrows
    keep their head and stretch the shaft, = and ≠ stretch their bars (the
    slash of ≠ stays), ≤ and ≥ are centred on the run.
    """
    spacer = font.newGlyph(SPACER)
    spacer.width = CELL
    for chars, symbol, how in LIGATURES:
        extra = (len(chars) - 1) * CELL
        g = font.newGlyph("_".join(chars) + ".code")
        g.width = CELL
        pen = DecomposingRecordingPen(font)
        font[symbol].draw(pen)
        pen.replay(g.getPen())
        b = g.getBounds(font)
        span = b.xMax - b.xMin
        for c in g.contours:
            cb = c.getBounds()
            bar = (cb.yMax - cb.yMin) < 0.45 * (cb.xMax - cb.xMin)
            for pt in c.points:
                if how == "right" and pt.x < b.xMin + 0.2 * span:
                    pt.x -= extra
                elif how == "left":
                    pt.x -= extra
                    if pt.x > b.xMax - extra - 0.2 * span:
                        pt.x += extra
                elif how == "bars":
                    pt.x -= extra / 2
                    if bar:
                        pt.x += -extra / 2 if pt.x < CELL / 2 - extra / 2 else extra / 2
                elif how == "centre":
                    pt.x -= extra / 2


def strip_ligatures(path: Path) -> None:
    """Empty every ligature lookup outside ccmp, so no run of characters becomes one glyph."""
    from fontTools.ttLib import TTFont

    font = TTFont(path)
    gsub = font["GSUB"].table
    ccmp = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "ccmp" for i in fr.Feature.LookupListIndex}
    emptied = 0
    for i, lookup in enumerate(gsub.LookupList.Lookup):
        if i in ccmp:
            continue
        for st in lookup.SubTable:
            st = st.ExtSubTable if lookup.LookupType == 7 else st
            if getattr(st, "LookupType", None) == 4 and st.ligatures:
                st.ligatures = {}
                emptied += 1
    font.save(path)
    print(f"{path.name}: {emptied} ligature subtables emptied")


def kind(g: Glyph) -> str:
    if not g.unicodes:
        return "other"
    return {"Lu": "upper", "Ll": "lower"}.get(unicodedata.category(chr(g.unicodes[0])), "other")


def ink_width(font, name: str) -> float:
    b = font[name].getBounds(font)
    return b.xMax - b.xMin


def base_letter(g: Glyph) -> str:
    if not g.unicodes:
        return ""
    return unicodedata.normalize("NFD", chr(g.unicodes[0]))[0]


def plan_scales(ref) -> dict[str, float]:
    """Horizontal scale for each outline glyph, decided on Regular."""
    scales = {}
    for g in ref:
        if not g.contours or g.components or g.width == 0:
            continue
        ink = ink_width(ref, g.name)
        if ink <= 0:
            continue
        ch = base_letter(g)
        cat = unicodedata.category(chr(g.unicodes[0])) if g.unicodes else ""
        base = g.name[:-3] if g.name.endswith(".sc") else ""
        if not g.unicodes and base in ref and ref[base].unicodes:
            # Inter draws Cyrillic н, м, т and я as small capitals (h.sc, m.sc, t.sc, r.sc):
            # fit them as the lowercase they stand for
            ch, cat = base_letter(ref[base]), "Ll"
        if ch in ARMS or ch in NATURAL:
            target = min(ink, MAX_INK["lower"] * CELL)
        elif ch in WIDE:
            target = min(ink, WIDE[ch] * CELL)
        elif cat in ("Ll", "Lu", "Nd"):
            share = (TARGET["figure"] if cat == "Nd"
                     else TARGET["lower_round" if ch in ROUND_LOWER else "lower"] if cat == "Ll"
                     else TARGET["upper_round" if ch in ROUND_UPPER else "upper"])
            target = KEEP_NATURAL * ink + (1 - KEEP_NATURAL) * share * CELL
        else:
            target = min(ink, MAX_INK[kind(g)] * CELL)
        scales[g.name] = min(1.35, max(0.55, target / ink))
    return scales


def _flatten(contour, steps: int = 16) -> list[tuple[float, float]]:
    """The outline as a polygon, cubics sampled at `steps` points each."""
    pts = contour.points
    n = len(pts)
    start = next(i for i, p in enumerate(pts) if p.type)
    ring = pts[start:] + pts[:start]
    out, prev, offs = [], ring[0], []
    for k in range(1, n + 1):
        p = ring[k % n]
        if p.type is None:
            offs.append(p)
            continue
        if len(offs) == 2:
            a, b, c, d = prev, offs[0], offs[1], p
            for j in range(1, steps + 1):
                t = j / steps
                u = 1 - t
                out.append((u**3 * a.x + 3 * u * u * t * b.x + 3 * u * t * t * c.x + t**3 * d.x,
                            u**3 * a.y + 3 * u * u * t * b.y + 3 * u * t * t * c.y + t**3 * d.y))
        else:
            out.append((p.x, p.y))
        prev, offs = p, []
    return out


def stem_edges(g: Glyph, y: float):
    """Left and right edge of the one stem crossing height y, or None."""
    xs = []
    for c in g.contours:
        poly = _flatten(c)
        for k in range(len(poly)):
            (x0, y0), (x1, y1) = poly[k - 1], poly[k]
            if (y0 - y) * (y1 - y) < 0:
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    xs.sort()
    return (xs[0], xs[-1]) if len(xs) == 2 else None


def stretch_arms(font, g: Glyph, share: float, slice_at: float, left_share: float | None = None) -> bool:
    """Widen what lies left and right of the stem so the ink reaches `share` of
    the cell. With `left_share`, the left side reaches exactly that share of the
    cell past the stem and the right side takes the rest."""
    edges = stem_edges(g, slice_at)
    if edges is None:
        return False
    sl, sr = edges
    b = g.getBounds(font)
    left, right = sl - b.xMin, b.xMax - sr
    if left + right <= 1:
        return False
    k = min(2.6, max(1.0, (share * CELL - (sr - sl)) / (left + right)))
    kl = kr = k
    if left_share is not None and left > 1 and right > 1:
        kl = left_share * CELL / left
        kr = min(2.6, max(1.0, (share * CELL - (sr - sl) - left_share * CELL) / right))
    remap = lambda x: sl - (sl - x) * kl if x < sl else sr + (x - sr) * kr if x > sr else x  # noqa: E731
    for c in g.contours:
        for p in c.points:
            p.x = remap(p.x)
    for a in g.anchors:
        a.x = remap(a.x)
    return True


def compensation(scale: float) -> float:
    """Share of the lost (or gained) stem weight to put back."""
    if scale >= 0.85:
        return 1.0
    return max(COMP_FLOOR, COMP_FLOOR + (1 - COMP_FLOOR) * (scale - 0.55) / 0.30)


def condense(g: Glyph, font, scale: float, stem: float, floors: list = ()) -> None:
    """Scale the outline about its ink centre, holding (part of) the stem weight
    without closing a counter (the zeros of ‰ and ‱ at Bold) or shrinking
    contour i below `floors[i]`."""
    b = g.getBounds(font)
    cx = (b.xMin + b.xMax) / 2
    for c in g.contours:
        for p in c.points:
            p.x = cx + (p.x - cx) * scale
    embolden_x(g, stem * (1 - scale) * compensation(scale), keep_counters=True, floors=floors)


def fit_to_cell(font, g: Glyph, scale: float, stem: float, origin: float | None = None) -> XMap:
    """Scale about the ink centre, then centre in the cell. `origin` is where
    the ink centre was before any earlier change (arms), for re-seating marks."""
    b = g.getBounds(font)
    cx = (b.xMin + b.xMax) / 2
    # each pass keeps a counter a fifth of its area before fitting, scaled, so passes cannot compound
    fifths = [abs(polygon_area([(p.x, p.y) for p in c.points])) / 5 for c in g.contours]
    if scale != 1.0:
        condense(g, font, scale, stem, [a * scale for a in fifths])
    # a heavier master can come out wider than Regular planned; hold it to the cell
    limit = FILL_MAX["wide" if base_letter(g) in WIDE else "other"] * CELL
    for _ in range(4):  # held stem weight adds ink back, so measure again
        bb = g.getBounds(font)
        ink = bb.xMax - bb.xMin
        if ink <= limit + 1:
            break
        extra = limit / ink
        scale *= extra
        condense(g, font, extra, stem, [a * scale for a in fifths])
    nb = g.getBounds(font)
    dx = CELL / 2 - (nb.xMin + nb.xMax) / 2
    for c in g.contours:
        for p in c.points:
            p.x += dx
    xmap = XMap(cx, CELL / 2, scale)
    for a in g.anchors:
        a.x = xmap(a.x)
    g.width = CELL
    return xmap if origin is None else XMap(origin, CELL / 2, scale)


def keep_marks_in_cell(font, margin: float = 12) -> None:
    """Nudge accents that hang past the cell (over a stem near its edge) back inside.

    Only the marks move; the letter keeps its place in the cell.
    """
    for g in font:
        if g.contours or len(g.components) < 2 or g.width == 0:
            continue
        b = g.getBounds(font)
        if b is None:
            continue
        shift = margin - b.xMin if b.xMin < 0 else (CELL - margin) - b.xMax if b.xMax > CELL else 0
        if not shift:
            continue
        for comp in g.components[1:]:
            t = list(comp.transformation)
            t[4] += shift
            comp.transformation = tuple(t)


def polygon(pts) -> Contour:
    return Contour(points=[Point(round(x), round(y), "line") for x, y in pts])


def stem_left_at(g: Glyph, y: float) -> float:
    """Leftmost outline crossing of the horizontal line at y (straight segments)."""
    xs = []
    for c in g.contours:
        pts = c.points
        for k in range(len(pts)):
            p, q = pts[k - 1], pts[k]
            if p.type and q.type and (p.y - y) * (q.y - y) < 0:
                xs.append(p.x + (y - p.y) * (q.x - p.x) / (q.y - p.y))
    return min(xs)


def draw_slabs(font, stem: float, bar: float) -> None:
    """Flags and foot slab, drawn in cell coordinates after fitting."""
    xh = font.info.xHeight
    cx = CELL / 2
    sl, sr = cx - stem / 2, cx + stem / 2
    flag = CELL * 0.20
    foot = CELL * 0.30

    g = font["idotless"]
    g.clearContours()
    g.appendContour(polygon([
        (cx - foot, 0), (cx + foot, 0), (cx + foot, bar), (sr, bar), (sr, xh),
        (sl - flag, xh), (sl - flag, xh - bar), (sl, xh - bar), (sl, bar), (cx - foot, bar),
    ]))

    for name, top in (("jdotless", xh), ("l", font["l"].getBounds(font).yMax)):
        g = font[name]
        left = stem_left_at(g, top - bar)
        g.appendContour(polygon([
            (left - flag, top - bar), (left + stem / 2, top - bar), (left + stem / 2, top), (left - flag, top),
        ]))


def bar_zero(font, stem: float) -> None:
    """A short vertical bar in the centre of the zero's counter."""
    g = font["zero"]
    b = g.getBounds(font)
    cx, cy = (b.xMin + b.xMax) / 2, (b.yMin + b.yMax) / 2
    h, w = (b.yMax - b.yMin) * 0.30, stem * 0.9
    g.appendContour(polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
                             (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]))


def write_designspace(paths, italic: bool = False) -> Path:
    name = italic_style if italic else (lambda style: style)
    ds = DesignSpaceDocument()
    ax = AxisDescriptor()
    ax.tag, ax.name, ax.minimum, ax.default, ax.maximum = "wght", "Weight", 100, 400, 700
    ax.map = WEIGHT_MAP
    ds.addAxis(ax)
    for style, (_, design) in MASTER_STYLES.items():
        s = SourceDescriptor()
        s.path = str(paths[style])
        s.familyName, s.styleName = FAMILY, name(style)
        s.location = {"Weight": design}
        ds.addSource(s)
    for i, style in enumerate(INSTANCES):
        inst = InstanceDescriptor()
        inst.familyName, inst.styleName = FAMILY, name(style)
        inst.location = {"Weight": dict(WEIGHT_MAP)[(i + 1) * 100]}
        ds.addInstance(inst)
    out = (OUT_ITALIC if italic else OUT) / f"KatagamiMono{'-Italic' if italic else ''}.designspace"
    ds.write(out)
    return out


CARONS = ("dcaron", "lcaron", "tcaron", "Lcaron")  # ď ľ ť Ľ, whose caron is Inter's comma-like alternate


def caron_splits(ref, flatten: list[str]) -> dict[str, int]:
    """For ď, ľ, ť and Ľ, which are flattened to be fitted whole, how many of
    their contours come from the letter; the rest are the caron."""
    counts = {}
    for name in CARONS:
        if name in flatten and len(ref[name].components) == 2:
            pen = DecomposingRecordingPen(ref)
            ref[name].components[0].draw(pen)
            counts[name] = sum(op == "closePath" for op, _ in pen.value)
    return counts


def untwist(font, drawn: dict[str, list]) -> None:
    """Undo the twists fitting puts in the cut ends of strokes. A straight cut that now runs the
    other way from Katagami Sans's Regular (the end of ɺ's tail inside its stem at Bold) has
    its two ends swapped back, where crossed they turned the tail inside out and cut a crack
    into the stem. A handle that now reaches past either end of its curve across (the top of
    the tail of ł beyond its slanted cut) is drawn back to that end, where it looped the curve
    over the cut into a spur. A contour keeps a repair only where it turns less of the contour
    inside out. `drawn` holds each fitted glyph's points before fitting."""
    for name, before in drawn.items():
        g = font[name]
        if [len(c.points) for c in g.contours] != [len(c) for c in before]:
            continue
        for c, was in zip(g.contours, before):
            pts = c.points
            n = len(pts)
            fitted = [(q.x, q.y) for q in pts]
            on = [i for i, q in enumerate(pts) if q.type is not None]
            for i, j in zip(on, on[1:] + on[:1]):
                a, b = pts[i], pts[j]
                if pts[j].type == "line" and (j - i) % n == 1:
                    (x0, y0), (x1, y1) = was[i], was[j]
                    if (b.x - a.x) * (x1 - x0) + (b.y - a.y) * (y1 - y0) < 0:
                        a.x, a.y, b.x, b.y = b.x, b.y, a.x, a.y
                    continue
                lo, hi = sorted((a.x, b.x))
                k = (i + 1) % n
                while k != j:
                    if pts[k].x < lo - 1 or pts[k].x > hi + 1:
                        pts[k].x = min(max(pts[k].x, lo), hi)
                    k = (k + 1) % n
            if [(q.x, q.y) for q in pts] != fitted:
                twisted = inside_out(_flat(Contour(points=[Point(x, y, q.type) for (x, y), q in zip(fitted, pts)])))
                if inside_out(_flat(c)) >= twisted - 1:
                    for q, (x, y) in zip(pts, fitted):
                        q.x, q.y = x, y


def split_carons(font, counts: dict[str, int]) -> None:
    """ď, ľ, ť and Ľ as two components again, the fitted letter and the fitted
    caron, so a reader of the font can tell the caron is not an apostrophe."""
    for name, n in counts.items():
        g = font[name]
        for suffix, contours in ((".letter", g.contours[:n]), (".caron", g.contours[n:])):
            part = font.newGlyph(name + suffix)
            part.width = g.width
            for c in contours:
                c.drawPoints(part.getPointPen())
        g.clearContours()
        g.components.append(Component(name + ".letter"))
        g.components.append(Component(name + ".caron"))


def keep_inter(fonts: dict, fea_files) -> None:
    """Undo the promotions of Katagami Sans named in `fea_files`: swapping a promoted pair again
    gives Inter's default back, each feature takes Inter's label again, and the small capitals
    of the capitals swapped are built again from them, as Sans builds its own."""
    import re

    promote_alternates(fonts, fea_files, FEATURES)
    capitals = set()
    for f in fonts.values():
        for fea in fea_files:
            old, new = SWAPPED_LABELS[fea]
            f.features.text = f.features.text.replace(f'name "{new}";', f'name "{old}";')
    for fea in fea_files:
        capitals |= {a for a, _ in re.findall(r"^sub\s+(\S+)\s+by\s+(\S+)\s*;", (FEATURES / fea).read_text(), re.M)}
    erase_open_corners(fonts, set(small_caps(fonts, capitals)))


def fit(italic: bool, work: Path) -> tuple[dict, dict]:
    """Katagami Sans's masters (an Italic's stood upright) with a Bold
    interpolated in `work`, fitted to the cell: alternates promoted, every
    glyph fitted, slabs, the zero's bar, composites re-seated and every
    advance one cell. Returns the masters and each one's stem and bar, read
    before fitting, for the glyphs drawn on the cell afterwards."""
    sans = SANS_ITALIC if italic else SANS
    files = {"Thin": "ThinItalic", "Regular": "Italic", "Black": "BlackItalic"} if italic else {s: s for s in ("Thin", "Regular", "Black")}
    masters = {style: ufoLib2.Font.open(sans / f"KatagamiSans-{name}.ufo", lazy=False) for style, name in files.items()}
    # the serif I, the tailed l and the long-flag 1 come promoted from Katagami Sans, and its spurred G
    # goes back in all three masters, so Bold's small capitals are interpolated as Sans's are
    t, y0 = (slant_tangent(masters["Regular"]) if italic else 0), masters["Regular"].info.xHeight / 2
    shear(masters, -t, y0)  # stand the Italic upright about half its x-height, as build_sans.py slanted it
    keep_inter(masters, SANS_ONLY)
    shear(masters, t, y0)
    kept = work / "sans"
    kept.mkdir(parents=True, exist_ok=True)
    shutil.copytree(sans / "features", kept / "features", dirs_exist_ok=True)
    for name in ("KatagamiSans-Italic.designspace", "KatagamiSans.designspace"):
        if (sans / name).exists():
            shutil.copy(sans / name, kept / name)
    for style, name in files.items():
        masters[style].save(kept / f"KatagamiSans-{name}.ufo", overwrite=True)
    fonts = {"Thin": masters["Thin"], "Regular": masters["Regular"],
             "Bold": ufoLib2.Font.open(interpolate_bold(italic, work, kept), lazy=False)}
    if italic:
        shear(fonts, -t, y0)
    complete_anchors(fonts)
    features = mono_features(fonts["Regular"].features.text, set(fonts["Regular"].keys()))
    flatten = composites_to_flatten(fonts["Regular"])
    carons = caron_splits(fonts["Regular"], flatten)
    for f in fonts.values():
        decompose(f, flatten)
    scales = plan_scales(fonts["Regular"])
    zero_width = {g.name for g in fonts["Regular"] if g.width == 0}
    measures = {}
    regular_stem = ink_width(fonts["Regular"], "idotless")
    dotted_anchors = dotted_circle_anchors(fonts["Regular"])
    drawn = {name: [[(q.x, q.y) for q in c.points] for c in fonts["Regular"][name].contours] for name in scales}
    fitted = ufoLib2.Font()  # Regular's glyphs as fitted, before slabs, bars and repairs: what Bold is held to

    for style, f in fonts.items():
        f.kerning.clear()
        f.groups.clear()
        f.features.text = features
        stem = ink_width(f, "idotless")
        b = f["hyphen"].getBounds(f)
        bar = b.yMax - b.yMin
        measures[style] = (stem, bar)
        old = snapshot(f)
        maps = {}
        for name, k in scales.items():
            g = f[name]
            origin = None
            ch = base_letter(fonts["Regular"][name])
            if ch in ARMS and ch == chr(g.unicodes[0]):
                share, at, *left_share = ARMS[ch]
                height = f.info.capHeight if ch.isupper() else f.info.xHeight
                b0 = g.getBounds(f)
                if stretch_arms(f, g, share, at * height, *left_share):
                    origin = (b0.xMin + b0.xMax) / 2
            if style == "Bold":
                drawn_as = (copy.deepcopy(g.contours), copy.deepcopy(g.anchors), g.width)
            maps[name] = fit_to_cell(f, g, k, stem, origin)
            if style == "Regular" and not g.components:
                kept = fitted.newGlyph(name)
                for c in g.contours:
                    kept.appendContour(copy.deepcopy(c))
            numeral = not NUMERALS.isdisjoint(g.unicodes)
            if style == "Bold" and name in fitted and (numeral or not keeps_shape(fitted, f, name)):
                # the stem weight put back fuses its parts or closes a counter at Bold (Ⅷ, ‰, Ἂ, Θ, Ⓦ):
                # it takes back less of it, the first share of BOLD_WEIGHT that keeps Regular's shape
                for share in (NUMERAL_WEIGHT,) if numeral else BOLD_WEIGHT:
                    g.clearContours()
                    g.clearAnchors()
                    for c in copy.deepcopy(drawn_as[0]):
                        g.appendContour(c)
                    for a in copy.deepcopy(drawn_as[1]):
                        g.appendAnchor(a)
                    g.width = drawn_as[2]
                    maps[name] = fit_to_cell(f, g, k, stem * share, origin)
                    if keeps_shape(fitted, f, name):
                        break
        draw_slabs(f, stem, bar)
        bar_zero(f, stem)
        for c in f["Q"].contours:  # fitting bends Q's tail where it crosses the bowl; straighten it again
            straighten_runs(c)
        untwist(f, drawn)
        reflow_composites(f, maps, old)
        keep_marks_in_cell(f)
        for g in f:
            g.width = 0 if g.name in zero_width else CELL
        # the dotted circle is drawn again on the cell, not fitted to it, so its dots stay round
        draw_dotted_circle(f, dot_size(stem, regular_stem), min(f.info.xHeight, MAX_INK["other"] * CELL), CELL, dotted_anchors)
        combining_double_acute(f)  # again from the fitted double acute
        split_carons(f, carons)
    return fonts, measures


def main(italic: bool = False) -> None:
    require_sans(italic)
    out = OUT_ITALIC if italic else OUT
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    fonts, measures = fit(italic, out / "instances")
    if italic:
        # each glyph is the roman's design, slanted (build_sans.py does the same for the members)
        roman, _ = fit(False, out / "roman-instances")
        distances = design_distances(fonts, roman)
        replaced = sorted(name for name, d in distances.items() if d > ITALIC_MATCH)
        romanize(fonts, roman, replaced)
        slope, pivot = slant_tangent(fonts["Regular"]), fonts["Regular"].info.xHeight / 2

    for style, f in fonts.items():
        stem, bar = measures[style]
        if italic:
            code_ligatures(f)
            shear({style: f}, slope, pivot)
        draw_box_glyphs(f, CELL, stem, bar)
        draw_terminal_glyphs(f, CELL, bar)
        if not italic:
            code_ligatures(f)
        f.info.postscriptIsFixedPitch = True
        f.info.openTypeOS2Panose = [2, 11, 5, 9, 2, 2, 3, 2, 2, 4]
        set_names(f, FAMILY, italic_style(style) if italic else style, MASTER_STYLES[style][0])
        if italic:
            f.info.styleMapStyleName = "italic" if style == "Regular" else None
        f.lib[FILTERS_KEY] = []  # Katagami Sans's corners are already erased where every master agrees
        assign_categories(f)
    unseat_marks(fonts["Regular"])

    shutil.copytree(FEATURES, out / "features")
    patch_ccmp(out / "features")
    patch_disambiguation(out / "features", [fea for fea in SANS_PROFILE.promote if fea not in SANS_ONLY])  # the swaps Mono's glyphs carry
    paths = {}
    for style, f in fonts.items():
        p = out / f"KatagamiMono-{(italic_style(style) if italic else style).replace(' ', '')}.ufo"
        f.save(p, overwrite=True)
        paths[style] = p
    if italic:
        # which glyphs took the roman's drawing, and how far every glyph was from it
        (out / "romanized.json").write_text(json.dumps(
            {"limit": ITALIC_MATCH, "replaced": replaced,
             "distances": {name: (None if math.isinf(d) else round(d, 1)) for name, d in distances.items()}}, indent=0))
    print(write_designspace(paths, italic))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--finish"]:
        strip_ligatures(Path(sys.argv[2]))
    else:
        main("--italic" in sys.argv)
