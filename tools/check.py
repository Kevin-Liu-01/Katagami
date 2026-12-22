#!/usr/bin/env python3
"""Check that the committed fonts are what README.md and SPEC.md say they are.

    .venv/bin/python -B tools/check.py

It reads fonts/, README.md, SPEC.md, the members' Google Fonts licenses and
METADATA.pb files in docs/google-fonts/ and the version of each master in sources/, tests a few pure
helpers of the build code, and writes nothing. It builds nothing and takes about twenty seconds.
"""

from __future__ import annotations

import plistlib
import re
import sys
import unittest
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from kerf_build.fontops import VERSION, _drawing, _side_by_side, assign_categories, cap_stem, even_tabular, follow_base, follow_drawings, patch_disambiguation, promote_alternates  # noqa: E402
from kerf_build.outline import XMap  # noqa: E402
from kerf_build.outline import inside_out, polygon_area, sound  # noqa: E402
from kerf_build.timing import _TOTALS, stage  # noqa: E402

MEMBERS = ("sans", "round", "text", "serif", "mono")
WIDE, MONO, CJK = (100, 400, 900), (100, 400, 700), (100, 100, 900)  # the weight axis: lowest, default, highest
# file under fonts/ -> glyphs, characters, weight axis, named instances
EXPECT = {
    "sans/KatagamiSans[wght].ttf": (15375, 8361, WIDE, 9), "sans/KatagamiSans-Italic[wght].ttf": (15376, 8361, WIDE, 9),
    "round/KatagamiRound[wght].ttf": (15375, 8361, WIDE, 9), "round/KatagamiRound-Italic[wght].ttf": (15376, 8361, WIDE, 9),
    "text/KatagamiText[wght].ttf": (15375, 8361, WIDE, 9), "text/KatagamiText-Italic[wght].ttf": (15376, 8361, WIDE, 9),
    "serif/KatagamiSerif[wght].ttf": (15384, 8361, WIDE, 9), "serif/KatagamiSerif-Italic[wght].ttf": (15385, 8361, WIDE, 9),
    "mono/KatagamiMono[wght].ttf": (4287, 3393, MONO, 7), "mono/KatagamiMono-Italic[wght].ttf": (4287, 3393, MONO, 7),
    "cjk/KatagamiCJKSC[wght].ttf": (8487, 7949, CJK, 9), "cjk/KatagamiCJKSC-Italic[wght].ttf": (8487, 7949, CJK, 9),
    "cjk/KatagamiCJKTC[wght].ttf": (15052, 14325, CJK, 9), "cjk/KatagamiCJKTC-Italic[wght].ttf": (15052, 14325, CJK, 9),
    "cjk/KatagamiCJKJP[wght].ttf": (12582, 7540, CJK, 9), "cjk/KatagamiCJKJP-Italic[wght].ttf": (12582, 7540, CJK, 9),
    "cjk/KatagamiCJKKR[wght].ttf": (12578, 12245, CJK, 9), "cjk/KatagamiCJKKR-Italic[wght].ttf": (12578, 12245, CJK, 9),
    # Katagami Sans for Google Fonts: Latin, Greek and Cyrillic, without the merged scripts (tools/build.sh)
    "googlefonts/KatagamiSans[wght].ttf": (3888, 2962, WIDE, 9), "googlefonts/KatagamiSans-Italic[wght].ttf": (3889, 2962, WIDE, 9),
}


def roman(key: str) -> str:
    return f"{key}/Katagami{key.title()}[wght].ttf"


def italic(key: str) -> str:
    return f"{key}/Katagami{key.title()}-Italic[wght].ttf"


def google_fonts(key: str) -> tuple[str, str] | None:
    """The member's roman and Italic for Google Fonts in fonts/googlefonts, when EXPECT lists them.
    tools/build.sh writes them, without the merged scripts, for a member with a METADATA.pb."""
    names = tuple(f"googlefonts/{Path(name).name}" for name in (roman(key), italic(key)))
    return names if all(name in EXPECT for name in names) else None


def fonts() -> list[str]:
    """Every file in fonts/ against EXPECT and the version in kerf_build/fontops.py."""
    bad = []
    on_disk = {p.relative_to(ROOT / "fonts").as_posix() for p in (ROOT / "fonts").glob("*/*.ttf")}
    bad += [f"fonts/{name}: it is in fonts/ or in EXPECT, and not in both" for name in sorted(on_disk ^ set(EXPECT))]
    version = {"name 5": f"Version {VERSION[0]}.{VERSION[1]:03d}", "head.fontRevision": round(VERSION[0] + VERSION[1] / 1000, 3)}
    for name in sorted(on_disk & set(EXPECT)):
        glyphs, characters, axis, instances = EXPECT[name]
        with TTFont(ROOT / "fonts" / name, lazy=True) as font:
            axes = font["fvar"].axes
            got = {"glyphs": font["maxp"].numGlyphs, "characters": len(font.getBestCmap()), "axes": [a.axisTag for a in axes],
                   "weight axis": (axes[0].minValue, axes[0].defaultValue, axes[0].maxValue), "named instances": len(font["fvar"].instances),
                   "name 5": font["name"].getDebugName(5), "head.fontRevision": round(font["head"].fontRevision, 3)}
        want = {"glyphs": glyphs, "characters": characters, "axes": ["wght"], "weight axis": axis, "named instances": instances, **version}
        bad += [f"fonts/{name}: {k} is {got[k]!r}, expected {want[k]!r}" for k in want if got[k] != want[k]]
    return bad


FIGURES = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"}


def tabular() -> list[str]:
    """Every member's tabular glyphs (a `tf` part in the name) at the lowest, default and highest
    weight: the figures share one advance, and the tabular glyphs together take at most Inter's
    three widths (figures and the signs that line up with them, brackets, punctuation)."""
    bad = []
    for key in MEMBERS:
        for name in (roman(key), italic(key)):
            with TTFont(ROOT / "fonts" / name, lazy=True) as font:
                names = [n for n in font.getGlyphOrder() if "tf" in n.split(".")[1:]]
                axis = font["fvar"].axes[0]
                for w in (axis.minValue, axis.defaultValue, axis.maxValue):
                    glyphs = font.getGlyphSet(location={"wght": w})
                    widths = {n: glyphs[n].width for n in names}
                    figures = {widths[n] for n in names if n.split(".")[0] in FIGURES}
                    if len(figures) > 1:
                        bad.append(f"fonts/{name}: the tabular figures take {len(figures)} advances at {w:g}, {min(figures)} to {max(figures)}")
                    if len(set(widths.values())) > 3:
                        bad.append(f"fonts/{name}: the tabular glyphs take {len(set(widths.values()))} advances at {w:g}, where Inter has three")
    return bad


def documents() -> list[str]:
    """Every count README.md and SPEC.md give, against EXPECT."""
    bad = []
    readme, spec = (ROOT / "README.md").read_text(), (ROOT / "SPEC.md").read_text()
    num = lambda s: int(s.replace(",", ""))  # noqa: E731

    def check(where: str, pattern: str, text: str, expected: tuple) -> None:
        m = re.search(pattern, text)
        if not m:
            bad.append(f"{where}: the sentence or table row this check reads is gone or reworded")
        elif tuple(num(g) for g in m.groups()) != expected:
            bad.append(f"{where}: the document says {tuple(num(g) for g in m.groups())}, the fonts have {expected}")

    for key in MEMBERS:
        r, i = EXPECT[roman(key)], EXPECT[italic(key)]
        check(f"README.md Members, Katagami {key.title()}", rf"\| \*\*Katagami {key.title()}\*\* \|[^|]*\| (\d+) to (\d+) \| ([\d,]+) and ([\d,]+) \|",
              readme, (r[2][0], r[2][2], r[0], i[0]))
    check("README.md, characters of a proportional member", r"Each proportional member maps ([\d,]+) characters", readme, (EXPECT[roman("sans")][1],))
    check("README.md, characters of the CJK companions", r"Katagami CJK SC \(([\d,]+) characters\), TC \(([\d,]+)\), JP \(([\d,]+)\) and KR \(([\d,]+)\)",
          readme, tuple(EXPECT[f"cjk/KatagamiCJK{c}[wght].ttf"][1] for c in ("SC", "TC", "JP", "KR")))
    # Sans, Round and Text share one count, roman and Italic; Serif adds its ss09 alternates
    for kind in (roman, italic):
        counts = {EXPECT[kind(key)][0] for key in ("sans", "round", "text")}
        if len(counts) > 1:
            bad.append(f"SPEC.md Coverage, Glyphs: Sans, Round and Text have {sorted(counts)} glyphs, where the table gives one count")
    check("SPEC.md Coverage, Glyphs",
          r"\| Glyphs \| ([\d,]+) in Sans, Round and Text and ([\d,]+) in Serif[^|]*\| ([\d,]+) in Sans, Round and Text and ([\d,]+) in Serif \| ([\d,]+) each",
          spec, (EXPECT[roman("sans")][0], EXPECT[roman("serif")][0], EXPECT[italic("sans")][0], EXPECT[italic("serif")][0], EXPECT[roman("mono")][0]))
    check("SPEC.md Coverage, Characters", r"\| Characters \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) each \|",
          spec, (EXPECT[roman("sans")][1], EXPECT[italic("sans")][1], EXPECT[roman("mono")][1]))
    if names := google_fonts("sans"):
        r, i = (EXPECT[name] for name in names)
        check("SPEC.md Google Fonts", r"The roman in `fonts/googlefonts/` has ([\d,]+) glyphs and ([\d,]+) characters, and the Italic ([\d,]+) and ([\d,]+)",
              spec, (r[0], r[1], i[0], i[1]))
    return bad


def licenses() -> list[str]:
    """Each member's Google Fonts license, docs/google-fonts/katagami<member>/OFL.txt: its first line
    is the copyright string (name 0) of the roman and Italic Google Fonts takes, the member's files in
    fonts/googlefonts where it has them (google_fonts) and its own otherwise, and the rest is the
    repository's OFL.txt after its own first line."""
    bad = []
    body = (ROOT / "OFL.txt").read_text().split("\n", 1)[1]
    for key in MEMBERS:
        path = ROOT / "docs" / "google-fonts" / f"katagami{key}" / "OFL.txt"
        if not path.exists():
            bad.append(f"{path.relative_to(ROOT)}: missing")
            continue
        first, rest = path.read_text().split("\n", 1)
        for name in google_fonts(key) or (roman(key), italic(key)):
            with TTFont(ROOT / "fonts" / name, lazy=True) as font:
                if font["name"].getDebugName(0) != first:
                    bad.append(f"{path.relative_to(ROOT)}: the first line is not name 0 of fonts/{name}")
        if rest != body:
            bad.append(f"{path.relative_to(ROOT)}: after the first line it differs from OFL.txt")
    return bad


def metadata() -> list[str]:
    """Each METADATA.pb in docs/google-fonts: every file its source block names, which Google Fonts'
    packager copies from the repository, is there."""
    bad = []
    for path in sorted((ROOT / "docs" / "google-fonts").glob("*/METADATA.pb")):
        for name in re.findall(r'source_file: "([^"]+)"', path.read_text()):
            if not (ROOT / name).is_file():
                bad.append(f"{path.relative_to(ROOT)}: names {name}, which is not in the repository")
    return bad


# the designspaces committed in sources/, which Google Fonts reads as Katagami Sans's editable sources
SOURCES = ("sans/KatagamiSans.designspace", "sans-italic/KatagamiSans-Italic.designspace")


def sources() -> list[str]:
    """Each designspace in sources/: it is one SOURCES names, its masters are there, and each master
    carries the fonts' version, so a release that rebuilt the fonts also committed the masters they
    were compiled from (sources/README.md)."""
    bad = []
    found = {p.relative_to(ROOT / "sources").as_posix() for p in (ROOT / "sources").glob("*/*.designspace")}
    bad += [f"sources/{name}: it is in sources/ or in SOURCES, and not in both" for name in sorted(found ^ set(SOURCES))]
    for name in sorted(found & set(SOURCES)):
        for master in DesignSpaceDocument.fromfile(ROOT / "sources" / name).sources:
            info = Path(master.path) / "fontinfo.plist"
            where = info.relative_to(ROOT).as_posix()
            if not info.exists():
                bad.append(f"{where}: missing, and sources/{name} names its master")
                continue
            plist = plistlib.loads(info.read_bytes())
            got = (plist.get("versionMajor"), plist.get("versionMinor"))
            if got != VERSION:
                bad.append(f"{where}: version {got}, where kerf_build/fontops.py and the fonts have {VERSION}")
    return bad


SQUARE = [(0, 0), (100, 0), (100, 100), (0, 100)]  # counter-clockwise, area 10,000
INNER = [(10, 10), (90, 10), (90, 90), (10, 90)]   # the same square drawn in by 10 units


class Outline(unittest.TestCase):
    """kerf_build/outline.py: the tests that decide whether a thinned or emboldened contour is kept."""

    def test_polygon_area_is_signed(self):
        self.assertEqual(polygon_area(SQUARE), 10000.0)
        self.assertEqual(polygon_area(SQUARE[::-1]), -10000.0)
        self.assertEqual(polygon_area([(0, 0), (1, 1)]), 0.0)

    def test_inside_out_is_the_area_wound_the_other_way(self):
        self.assertAlmostEqual(inside_out(SQUARE), 0.0, places=3)
        self.assertAlmostEqual(inside_out(SQUARE[::-1]), 0.0, places=3)
        # a corner pulled through itself: two triangles of 400 units, one wound each way
        lobed = [(0, 0), (100, 0), (100, 100), (140, 140), (140, 100), (100, 140), (100, 100), (0, 100)]
        self.assertAlmostEqual(inside_out(lobed), 400.0, places=3)

    def test_sound_keeps_a_contour_that_stays_inside_itself(self):
        self.assertTrue(sound(SQUARE, INNER))
        self.assertTrue(sound(SQUARE, [(20, 20), (70, 20), (70, 70), (20, 70)]))  # a quarter of the area
        self.assertTrue(sound([(0, 0), (1, 1)], INNER))  # nothing to compare with

    def test_sound_refuses_a_contour_that_turned_shrank_or_left(self):
        self.assertFalse(sound(SQUARE, INNER[::-1]))  # turned the other way round
        self.assertFalse(sound(SQUARE, [(40, 40), (60, 40), (60, 60), (40, 60)]))  # under a fifth of the area
        self.assertFalse(sound(SQUARE, [(60, 60), (140, 60), (140, 140), (60, 140)]))  # moved outside itself
        self.assertFalse(sound(SQUARE, INNER, floor=7000))  # under the floor
        self.assertFalse(sound(SQUARE, [(10, 10), (90, 10), (90, 90), (120, 120), (120, 90), (90, 120), (90, 90), (10, 90)]))  # a new lobe


class Promotions(unittest.TestCase):
    """kerf_build/fontops.py: the Disambiguation sets keep a promoted pair, and the capital stem leaves out the serif I's slabs."""

    def test_disambiguation_keeps_the_promoted_forms(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "cv05-l-tail.fea").write_text("# note\nsub l by l.ss02;\nsub lslash by lslash.ss02;\n")
            for fea in ("ss02-disambiguation.fea", "ss04-disambiguation.fea"):
                (d / fea).write_text('featureNames { name "Disambiguation"; };\n# l\nsub l by l.ss02;\n'
                                     "sub lslash by lslash.ss02;\nsub germandbls by germandbls.1;\nsub zero by zero.slash;\n")
            patch_disambiguation(d, ["cv05-l-tail.fea"])
            for fea in ("ss02-disambiguation.fea", "ss04-disambiguation.fea"):
                text = (d / fea).read_text()
                self.assertNotIn("sub l by", text)
                self.assertNotIn("sub lslash by", text)
                for kept in ("featureNames", "sub germandbls by germandbls.1;", "sub zero by zero.slash;"):
                    self.assertIn(kept, text)

    def test_even_tabular_centres_each_glyph_in_its_class(self):
        import ufoLib2
        from ufoLib2.objects import Component, Contour, Point
        font = ufoLib2.Font()
        for name, width in (("zero.tf", 1300), ("plus.tf", 1300), ("nine.tf", 1276), ("colon.tf", 522)):
            g = font.newGlyph(name)
            g.width = width
            g.contours.append(Contour(points=[Point(100, 0, "line"), Point(width - 100, 0, "line"), Point(width - 100, 700, "line")]))
        font.newGlyph("nine.tf.ss01").components.append(Component("nine.tf"))  # a tabular composite moves with its part
        font["nine.tf.ss01"].width = 1276
        font.newGlyph("nine.circled").components.append(Component("nine.tf", (1, 0, 0, 1, 50, 0)))  # a glyph built from it keeps its drawing
        shifts = even_tabular({"Regular": font}, [{"zero.tf", "plus.tf", "nine.tf", "nine.tf.ss01"}, {"colon.tf"}])["Regular"]
        self.assertEqual({font[n].width for n in ("zero.tf", "plus.tf", "nine.tf", "nine.tf.ss01")}, {1300})
        self.assertEqual(font["colon.tf"].width, 522)
        self.assertEqual(shifts, {"nine.tf": 12, "nine.tf.ss01": 12})
        self.assertEqual(font["nine.tf"].contours[0].points[0].x, 112)
        self.assertEqual(font["nine.tf.ss01"].components[0].transformation[4], 0)  # its part already moved 12
        self.assertEqual(font["nine.circled"].components[0].transformation[4], 38)

    def test_cap_stem_is_the_stem_halfway_up(self):
        import ufoLib2
        f = ufoLib2.Font()
        f.info.capHeight = 1490
        g = f.newGlyph("I")
        c = ufoLib2.objects.Contour()
        # Inter's serif I at Regular (I.1): slabs 719 units wide on a stem 190 wide
        for x, y in ((92, 0), (811, 0), (811, 168), (547, 168), (547, 1322), (811, 1322), (811, 1490),
                     (92, 1490), (92, 1322), (357, 1322), (357, 168), (92, 168)):
            c.points.append(ufoLib2.objects.Point(x, y, "line"))
        g.appendContour(c)
        self.assertEqual(cap_stem(f), 190)


class Parts(unittest.TestCase):
    """kerf_build/fontops.py: a part drawn on a base follows the base, and letters set side by side follow each other."""

    def test_a_bar_spans_the_base_and_a_horn_keeps_its_width(self):
        from ufoLib2.objects import Contour, Glyph, Point
        g = Glyph("Theta")
        bar = [(200, 700), (800, 700), (800, 780), (200, 780)]  # wider than tall, inside the base's ink
        horn = [(900, 900), (980, 900), (980, 1300), (900, 1300)]  # taller than wide, past the base's right edge
        arm = [(-300, 1400), (-50, 1400), (-50, 1490), (-300, 1490)]  # wider than tall, left of the base
        for pts in (bar, horn, arm):
            g.contours.append(Contour(points=[Point(x, y, "line") for x, y in pts]))
        follow_base(g, XMap(100, 100, 0.9), (100, 900), 0)  # the base narrowed about its left edge
        xs = lambda i: [p.x for p in g.contours[i].points]  # noqa: E731
        self.assertEqual(xs(0), [190.0, 730.0, 730.0, 190.0])  # mapped point by point, as the base's outline was
        self.assertEqual(xs(1), [820.0, 900.0, 900.0, 820.0])  # moved whole with the base's right edge
        self.assertEqual(xs(2), [-300, -50, -50, -300])  # with the base's left edge, which did not move

    def test_side_by_side_finds_letters_set_after_each_other(self):
        import ufoLib2
        from ufoLib2.objects import Component
        f = ufoLib2.Font()
        for name, width in (("I", 550), ("J", 1169), ("acutecomb", 0)):
            f.newGlyph(name).width = width
        ij = f.newGlyph("IJ")
        ij.unicodes, ij.width = [0x0132], 1719
        ij.components += [Component("I"), Component("J", (1, 0, 0, 1, 550, 0))]
        iacute = f.newGlyph("Iacute")
        iacute.unicodes, iacute.width = [0x00CD], 550
        iacute.components += [Component("I"), Component("acutecomb", (1, 0, 0, 1, 100, 400))]
        self.assertEqual(_side_by_side(f), ["IJ"])

    def test_glyphs_on_a_letter_drawn_anew_follow_it(self):
        """The plain I becomes the serif I, 353 units wider: Ι takes its advance, Ί keeps its tonos
        where it was and sets the I after it at the serif I's tonos anchor, as Inter's own Ί.1 does,
        an accent moves with the top anchor, Ⅳ sets its V after the new I, and a tabular cell keeps
        its advance."""
        import ufoLib2
        from ufoLib2.objects import Component, Contour, Point
        f = ufoLib2.Font()

        def drawn(name, width, x0, x1, y0=0, y1=1490, anchors=()):
            g = f.newGlyph(name)
            g.width = width
            g.contours.append(Contour(points=[Point(x, y, "line") for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]))
            for name, x, y in anchors:
                g.appendAnchor({"name": name, "x": x, "y": y})

        def built(name, width, parts, anchors=()):
            g = f.newGlyph(name)
            g.width = width
            g.components += [Component(base, (1, 0, 0, 1, x, y)) for base, x, y in parts]
            for name, x, y in anchors:
                g.appendAnchor({"name": name, "x": x, "y": y})

        drawn("I", 550, 180, 370, anchors=[("top", 275, 1490), ("tonos", 180, 1490)])
        drawn("V", 1413, 20, 1393)
        drawn("tonos", 553, 162, 389, 1264, 1558, anchors=[("_tonos", 525, 1558)])
        drawn("acutecomb", 0, 200, 350, 1600, 1800, anchors=[("_top", 275, 1490)])
        built("Iota", 550, [("I", 0, 0)])
        built("Iotatonos", 831, [("I", 281, 0), ("tonos", -64, -68)], anchors=[("top", 556, 1490)])
        built("Iacute", 550, [("I", 0, 0), ("acutecomb", 0, 0)])
        built("romanfour", 1963, [("I", 0, 0), ("V", 550, 0)])
        built("I.tf", 1328, [("I", 300, 0)])
        before = {g.name: _drawing(f, g) for g in f}
        serif = f["I"]
        serif.clearContours()
        serif.clearAnchors()
        serif.contours.append(Contour(points=[Point(x, y, "line") for x, y in ((92, 0), (811, 0), (811, 1490), (92, 1490))]))
        for name, x in (("top", 452), ("tonos", 108)):
            serif.appendAnchor({"name": name, "x": x, "y": 1490})
        serif.width = 903
        names = ("Iota", "Iotatonos", "Iacute", "romanfour", "I.tf")
        follow_drawings(f, {name: [0] for name in names}, {"romanfour"}, before, set())
        seated = {name: (f[name].width, [c.transformation[4] for c in f[name].components]) for name in names}
        self.assertEqual(seated, {"Iota": (903, [0]), "Iotatonos": (1256, [353, -64]), "Iacute": (903, [0, 177]),
                                  "romanfour": (2316, [0, 903]), "I.tf": (1328, [300])})
        self.assertEqual([(a.name, a.x) for a in f["Iotatonos"].anchors], [("top", 805)])

    def test_a_variant_swaps_with_its_pair(self):
        """Inter's cv05 swaps l and ldot and leaves out ldot.ss07, which swaps with them: it takes
        the tailed l and the advance Inter drew for it, and ldot.ss02.ss07 the plain l."""
        import tempfile
        import ufoLib2
        from ufoLib2.objects import Component
        f = ufoLib2.Font()
        for name, width in (("l", 496), ("l.ss02", 564), ("dot", 410), ("dot.ss07", 430)):
            f.newGlyph(name).width = width
        for name, width, parts in (("ldot", 736, ("l", "dot")), ("ldot.ss02", 804, ("l.ss02", "dot")),
                                   ("ldot.ss07", 736, ("l", "dot.ss07")), ("ldot.ss02.ss07", 804, ("l.ss02", "dot.ss07"))):
            g = f.newGlyph(name)
            g.width = width
            g.components += [Component(base, (1, 0, 0, 1, x, 0)) for base, x in zip(parts, (0, 306))]
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "cv05.fea").write_text("sub l by l.ss02;\nsub ldot by ldot.ss02;\n")
            promote_alternates({"Regular": f}, ["cv05.fea"], Path(tmp))
        built = {name: (f[name].width, [(c.baseGlyph, c.transformation[4]) for c in f[name].components]) for name in ("ldot.ss07", "ldot.ss02.ss07")}
        self.assertEqual(built, {"ldot.ss07": (804, [("l", 0), ("dot.ss07", 306)]), "ldot.ss02.ss07": (736, [("l.ss02", 0), ("dot.ss07", 306)])})


class MonoG(unittest.TestCase):
    """Katagami Mono keeps the G it had through 1.8, without a spur, and cv10 sets the spur: 1.9
    gave Sans the spurred G, and Mono, fitted from Sans's masters, took it by mistake. The G,
    its accented, circled and squared forms and its small capitals are 1.8's point for point.
    cv10's spurred forms are Sans's, whose squaring 1.9 corrected, so they are checked for the
    spur only."""

    @classmethod
    def setUpClass(cls):
        import subprocess
        import tempfile
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = {}
        for name in (roman("mono"), italic("mono")):
            got = subprocess.run(["git", "-C", str(ROOT), "show", f"v1.8:fonts/{name}"], capture_output=True)
            if got.returncode:
                raise unittest.SkipTest("the tag v1.8 is not in this checkout")
            path = Path(cls.tmp.name) / Path(name).name
            path.write_bytes(got.stdout)
            cls.old[name] = path

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @staticmethod
    def cv10(font) -> tuple:
        gsub, label, pairs = font["GSUB"].table, None, {}
        for rec in gsub.FeatureList.FeatureRecord:
            if rec.FeatureTag == "cv10":
                label = font["name"].getDebugName(rec.Feature.FeatureParams.FeatUILabelNameID)
                for i in rec.Feature.LookupListIndex:
                    for st in gsub.LookupList.Lookup[i].SubTable:
                        pairs.update(getattr(getattr(st, "ExtSubTable", st), "mapping", {}) or {})
        return label, pairs

    def test_G_and_cv10_are_18s(self):
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        for name, old_path in self.old.items():
            with TTFont(old_path) as old, TTFont(ROOT / "fonts" / name) as new:
                self.assertEqual(self.cv10(new), self.cv10(old), name)
                label, pairs = self.cv10(old)
                glyf = old["glyf"]
                gs = set(pairs)
                # in the roman also every glyph built on them (Ⓖ, ₲, Ģ's alternates) and G's small capitals.
                # The Italic's small capitals all moved by a unit in 1.9, when the capital stem began to be
                # measured halfway up, and 1.8's Italic set the G of Ģ.ss03 10 units off Ģ's
                if "Italic" not in name:
                    gs |= {g for g in old.getGlyphOrder() if glyf[g].isComposite() and not g.endswith(".smcp")
                           and any(c.glyphName in gs for c in glyf[g].components)}
                    gs |= {g + ".smcp" for g in ("g", "gacute", "gbar", "gbreve", "gcaron", "gcircumflex", "gcommaaccent", "gdotaccent", "ghook", "gmacron")}
                spurred = new.getGlyphSet(location={"wght": 400})
                for a, b in pairs.items():
                    pa, pb = DecomposingRecordingPen(spurred), DecomposingRecordingPen(spurred)
                    spurred[a].draw(pa)
                    spurred[b].draw(pb)
                    self.assertGreater(sum(op == "closePath" for op, _ in pb.value), sum(op == "closePath" for op, _ in pa.value), f"{name}: {b} has a spur")
                for w in (100, 400, 700):
                    a, b = old.getGlyphSet(location={"wght": w}), new.getGlyphSet(location={"wght": w})
                    for g in sorted(gs):
                        pa, pb = DecomposingRecordingPen(a), DecomposingRecordingPen(b)
                        a[g].draw(pa)
                        b[g].draw(pb)
                        self.assertEqual(a[g].width, b[g].width, f"{name} {g} at {w}")
                        self.assertEqual([op for op, _ in pa.value], [op for op, _ in pb.value], f"{name} {g} at {w}")
                        for (_, pts_a), (_, pts_b) in zip(pa.value, pb.value):
                            for (xa, ya), (xb, yb) in zip(pts_a, pts_b):
                                # a small capital Mono builds on its interpolated Bold is a unit off the one interpolated from Sans's masters
                                self.assertLessEqual(max(abs(xa - xb), abs(ya - yb)), 1 if g.endswith(".smcp") else 0.5, f"{name} {g} at {w}")


class Timing(unittest.TestCase):
    """kerf_build/timing.py: a stage entered twice is one line of the table, summed."""

    def test_a_stage_entered_twice_is_counted_twice(self):
        for _ in range(2):
            with stage("check.py"):
                pass
        self.assertEqual(_TOTALS.pop("check.py")[1], 2)  # popped, so the table printed at exit stays empty


class SiteHelpers(unittest.TestCase):
    """tools/build_site.py: the code point runs the web stylesheet and the glyph tables are written from, and
    the tests that keep a web font slice or a zip on a rerun only when it was made from the fonts now."""

    @classmethod
    def setUpClass(cls):
        try:
            import build_site
        except (Exception, SystemExit) as error:
            raise unittest.SkipTest(f"tools/build_site.py did not import here: {error!r}")
        cls.site = build_site

    @staticmethod
    def points(css: str) -> set[int]:
        out = set()
        for run in filter(None, css.split(",")):
            lo, _, hi = run.removeprefix("U+").partition("-")
            out |= set(range(int(lo, 16), int(hi or lo, 16) + 1))
        return out

    def test_unicode_range_joins_runs(self):
        self.assertEqual(self.site.unicode_range({0x41, 0x42, 0x43, 0x61}), "U+41-61")
        self.assertEqual(self.site.unicode_range({0x41, 0x140}), "U+41-140")
        self.assertEqual(self.site.unicode_range({0x41, 0x141}), "U+41,U+141")  # a gap of 256 or more is not joined
        self.assertEqual(self.site.unicode_range(set()), "")

    def test_unicode_range_never_claims_another_face(self):
        avoid = set(range(0x900, 0x980))
        css = self.site.unicode_range({0x8FE, 0x8FF, 0x980, 0x981}, avoid=avoid)
        self.assertEqual(css, "U+8FE-8FF,U+980-981")
        self.assertFalse(self.points(css) & avoid)
        self.assertEqual(self.site.unicode_range({0x41, 0x42, 0x43, 0x61}, avoid={0x50}), "U+41-43,U+61")

    def test_cmap_runs_round_trip(self):
        chars = [(65, "A", 1200, "a"), (66, "B", 1200, "a"), (70, "F", 1100, "b"), (71, "G", 1300, "a")]
        packed = self.site.cmap_runs(chars, ["a", "b"])
        self.assertEqual(packed, {"runs": [65, 2, 3, 2], "kinds": [0, 2, 1, 1, 0, 1]})
        cps, end = [], 0
        for gap, length in zip(packed["runs"][::2], packed["runs"][1::2]):
            cps += range(end + gap, end + gap + length)
            end += gap + length
        self.assertEqual(cps, [c[0] for c in chars])
        self.assertEqual(self.site.cmap_runs([], ["a"]), {"runs": [], "kinds": []})

    def test_a_slice_is_kept_only_when_cut_from_the_fonts_now(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            new, old, copy, out = (Path(tmp) / name for name in ("new.ttf", "old.ttf", "copy.ttf", "KatagamiSans.woff2"))
            new.write_bytes(b"2.0")
            old.write_bytes(b"1.9.3")
            copy.write_bytes(b"2.0")
            key = self.site.slice_key(new, [0x41])
            self.assertEqual(self.site.slice_key(copy, [0x41]), key)  # the bytes count, not the path or the time
            self.assertNotEqual(self.site.slice_key(old, [0x41]), key)
            self.assertNotEqual(self.site.slice_key(new, [0x41, 0x42]), key)
            out.write_bytes(b"cut from 2.0")
            record = {}
            self.assertFalse(self.site.made_from(out, key, record))  # nothing says what it was cut from
            record[out.name] = [key, self.site.digest(out)]
            self.assertTrue(self.site.made_from(out, key, record))
            self.assertFalse(self.site.made_from(out, self.site.slice_key(old, [0x41]), record))
            # a new checkout of the site writes the last release's slice after the fonts, under the same name
            out.write_bytes(b"cut from 1.9.3")
            self.assertFalse(self.site.made_from(out, key, record))
            out.unlink()
            self.assertFalse(self.site.made_from(out, key, record))

    def test_a_zip_is_kept_only_when_its_comment_names_its_files(self):
        import tempfile
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            font, zpath = Path(tmp) / "KatagamiSans[wght].ttf", Path(tmp) / "Katagami.zip"
            font.write_bytes(b"2.0")
            key = self.site.files_key([font])
            self.assertFalse(self.site.zip_holds(zpath, key))  # no zip
            zpath.write_bytes(b"half a zip")
            self.assertFalse(self.site.zip_holds(zpath, key))
            with zipfile.ZipFile(zpath, "w") as z:
                z.writestr("KatagamiSans[wght].ttf", b"1.9.3")
                z.comment = b"0123456789abcdef"
            self.assertFalse(self.site.zip_holds(zpath, key))
            with zipfile.ZipFile(zpath, "w") as z:
                z.writestr("KatagamiSans[wght].ttf", b"2.0")
                z.comment = key.encode()
            self.assertTrue(self.site.zip_holds(zpath, key))
            self.assertNotEqual(self.site.files_key([font], "another cut"), key)


class DottedCircle(unittest.TestCase):
    """tools/build_sans.py: Katagami Serif's dotted circle takes its dots from the stem kept before the serifs."""

    @classmethod
    def setUpClass(cls):
        try:
            import build_sans
            import ufoLib2
        except (Exception, SystemExit) as error:
            raise unittest.SkipTest(f"tools/build_sans.py did not import here: {error!r}")
        cls.build_sans, cls.ufoLib2 = build_sans, ufoLib2

    def master(self, serifed_i: float, kept_stem: float):
        """A master with an x-height of 1020, an o, and an i that measures `serifed_i` with its serifs."""
        f = self.ufoLib2.Font()
        f.info.unitsPerEm, f.info.xHeight = 2048, 1020
        for name, x0, x1, width in (("idotless", 60, 60 + serifed_i, serifed_i + 120), ("o", 80, 1080, 1160)):
            g = f.newGlyph(name)
            g.width = width
            c = self.ufoLib2.objects.Contour()
            for x, y in ((x0, 0), (x1, 0), (x1, 1020), (x0, 1020)):
                c.points.append(self.ufoLib2.objects.Point(x, y, "line"))
            g.appendContour(c)
        f.lib[self.build_sans.SERIF_STEM_KEY] = kept_stem  # what cut_serifs keeps
        return f

    def test_dots_follow_the_stem_before_the_serifs(self):
        fonts = {"Thin": self.master(239, 44), "Regular": self.master(467, 173), "Black": self.master(680, 386)}
        self.build_sans.dotted_circle(fonts)
        for style, dot in (("Thin", 61), ("Regular", 121), ("Black", 181)):
            g = fonts[style]["uni25CC"]
            xs = [p.x for p in g.contours[0].points]
            bounds = g.getBounds(fonts[style])
            self.assertAlmostEqual(max(xs) - min(xs), dot, delta=1, msg=style)
            self.assertAlmostEqual(bounds.yMax - bounds.yMin, 1020, delta=1, msg=style)

class Categories(unittest.TestCase):
    """kerf_build/fontops.py assign_categories: which zero-width glyphs are GDEF marks."""

    def test_private_use_marks_and_alternates_of_marks_are_marks(self):
        import ufoLib2
        from ufoLib2.objects import Anchor
        font = ufoLib2.Font()
        for name, unicodes, width, anchors in (
                ("acutecomb", [0x0301], 0, [Anchor(0, 0, "_top")]),
                ("archdblsubcomb", [0xEEAA], 0, []),  # Inter's mark in the private use area
                ("uni20DC", [0x20DC], 0, []),           # a combining mark without anchors
                ("uni20DC.ss07", [0xE2C2], 0, []),      # its alternate
                ("uni200B", [0x200B], 0, []),           # zero width space: a format character
                ("a", [0x61], 1100, []),
                ("a.ss07", [], 0, [])):                 # an empty alternate of a base
            g = font.newGlyph(name)
            g.unicodes, g.width, g.anchors = unicodes, width, anchors
        assign_categories(font)
        marks = {n for n, c in font.lib["public.openTypeCategories"].items() if c == "mark"}
        self.assertEqual(marks, {"acutecomb", "archdblsubcomb", "uni20DC", "uni20DC.ss07"})


def small_cap_gaps(path, merged=()) -> list[str]:
    """The letters of a font that no small capital reaches, as Fontspector's missing_small_caps_glyphs
    reads them: each lowercase letter (Ll) must be on the left of an smcp substitution and each
    capital (Lu) on the left of a c2sc one. Code points in the `merged` ranges are left out."""
    import unicodedata
    left = {"smcp": set(), "c2sc": set()}
    with TTFont(path, lazy=True) as font:
        gsub = font["GSUB"].table
        for rec in gsub.FeatureList.FeatureRecord:
            if rec.FeatureTag not in left:
                continue
            for i in rec.Feature.LookupListIndex:
                for st in gsub.LookupList.Lookup[i].SubTable:
                    st = getattr(st, "ExtSubTable", st)
                    for kind in ("mapping", "alternates", "ligatures"):  # single and multiple, alternate, ligature
                        left[rec.FeatureTag] |= set(getattr(st, kind, None) or ())
        cmap = font.getBestCmap()
    gaps = []
    for u, name in sorted(cmap.items()):
        cat = unicodedata.category(chr(u))
        if cat in ("Ll", "Lu") and not any(lo <= u <= hi for lo, hi in merged) and name not in left["smcp" if cat == "Ll" else "c2sc"]:
            gaps.append(f"{chr(u)} U+{u:04X} {name}")
    return gaps


def overhangs(path, merged=(), limit=40) -> list[tuple[int, str]]:
    """The glyphs of a font in which a letter they are set from runs past the glyph's advance by more
    than `limit` units beyond how far it runs past its own, at the lowest, default and highest weight.
    The letters are the components that are a letter or a figure themselves (Ι's I, Ⅵ's V and I), set
    unscaled on the baseline. An accent may hang past the advance, as Inter draws ĩ and ḽ, and does
    not count. Code points in the `merged` ranges are left out."""
    import unicodedata

    import uharfbuzz as hb
    from fontTools.pens.recordingPen import RecordingPen
    out = []
    with TTFont(path) as tt:
        cmap, glyf = tt.getBestCmap(), tt["glyf"]
        gid = {name: i for i, name in enumerate(tt.getGlyphOrder())}
        code = {}
        for u, name in sorted(cmap.items()):
            code.setdefault(name, u)

        def letter(name: str) -> bool:
            u = code.get(name)
            if u is not None and 0xE000 <= u <= 0xF8FF:  # Inter's alternates (I.1) are read as their letter
                u = code.get(name.split(".")[0])
            return u is not None and not 0xE000 <= u <= 0xF8FF and unicodedata.category(chr(u))[0] in "LN"

        font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        axis = tt["fvar"].axes[0]
        for w in (axis.minValue, axis.defaultValue, axis.maxValue):
            glyphs = tt.getGlyphSet(location={"wght": w})
            font.set_variations({"wght": w})
            for u, name in sorted(cmap.items()):
                if not glyf[name].isComposite() or any(lo <= u <= hi for lo, hi in merged):
                    continue
                pen = RecordingPen()
                glyphs[name].draw(pen)
                advance = font.get_glyph_h_advance(gid[name])
                for _, (base, t) in pen.value:
                    e = font.get_glyph_extents(gid[base])
                    if not letter(base) or tuple(t[:4]) != (1, 0, 0, 1) or t[5] or e is None or not e.width:
                        continue
                    right = e.x_bearing + e.width
                    past, own = t[4] + right - advance, right - font.get_glyph_h_advance(gid[base])
                    if past > 0 and past - own > limit:
                        out.append((u, f"{chr(u)} U+{u:04X} {name} at {w:g}: its {base} runs {past:.0f} past the advance, {past - own:.0f} more than its own"))
    return out


# Letters that ran past their glyph's advance before Katagami 1.9 and are left for a later fix: ḟ, ẟ,
# Ỻ, Ʃ and ⅴ in every proportional member, the letters Katagami Serif sets side by side (Ⅳ, Ы, Ѹ, ℉,
# ʩ) and a few Italic and Mono forms.
KNOWN_OVERHANGS = {
    "sans": {0x01A9, 0x01C1, 0x0374, 0x0426, 0x1E1F, 0x1E9F, 0x1EFA, 0x2174, 0x217E, 0xE23A},
    "round": {0x01A9, 0x01C1, 0x0374, 0x0426, 0x1E1F, 0x1E9F, 0x1EFA, 0x2174, 0x217E, 0xE23A},
    "text": {0x01A9, 0x01C1, 0x0374, 0x0426, 0x1E1F, 0x1E9F, 0x1EFA, 0x2174, 0x217E, 0xE23A},
    "serif": {0x01A9, 0x01C1, 0x02A9, 0x02BA, 0x0374, 0x0376, 0x0426, 0x042B, 0x044B, 0x0478, 0x0479, 0x04F8, 0x04F9,
              0x1E1F, 0x1E9F, 0x1EFA, 0x1F8C, 0x1F8E, 0x2109, 0x2163, 0x2168, 0x2173, 0x2174, 0x2178, 0x217E,
              0xE23A, 0xE296, 0xE29F, 0xEE11},
    "mono": {0x0376, 0xE078, 0xEEB2, 0xEEBC},
}


class Overhangs(unittest.TestCase):
    """The letters a glyph is set from keep within its advance as they keep within their own, so a glyph
    built on a letter that Katagami draws anew takes the new letter's advance. Through 1.9.3 and 2.0,
    Ι, Ӏ, Ί, Ϊ and the Roman numerals kept the plain I's advance around the serif I and ran 261 units
    into the next letter at Regular (promote_alternates, follow_drawings)."""

    @classmethod
    def setUpClass(cls):
        try:
            from build_world import SCRIPTS
        except (Exception, SystemExit) as error:
            raise unittest.SkipTest(f"tools/build_world.py did not import here: {error!r}")
        cls.merged = [r for ranges in SCRIPTS.values() for r in ranges]

    def test_no_letter_runs_past_its_glyph(self):
        for key in MEMBERS:
            for name in (roman(key), italic(key)) + (google_fonts(key) or ()):
                with self.subTest(font=name):
                    found = [line for u, line in overhangs(ROOT / "fonts" / name, self.merged) if u not in KNOWN_OVERHANGS[key]]
                    if found:
                        self.fail(f"fonts/{name}: {len(found)} glyphs run past their advance: " + "; ".join(found[:8]))


class SmallCaps(unittest.TestCase):
    """tools/build_sans.py small_caps: smcp reaches every lowercase letter and c2sc every capital of
    Latin, Greek and Cyrillic in every member. The merged scripts' letters are Noto's and are left out."""

    @classmethod
    def setUpClass(cls):
        try:
            from build_world import SCRIPTS
        except (Exception, SystemExit) as error:
            raise unittest.SkipTest(f"tools/build_world.py did not import here: {error!r}")
        cls.merged = [r for ranges in SCRIPTS.values() for r in ranges]

    def test_every_letter_has_a_small_capital(self):
        for key in MEMBERS:
            for name in (roman(key), italic(key)):
                with self.subTest(font=name):
                    gaps = small_cap_gaps(ROOT / "fonts" / name, self.merged)
                    if gaps:
                        self.fail(f"fonts/{name}: {len(gaps)} letters have no small capital: {', '.join(gaps[:12])}")

    def test_dotless_i_and_j_take_the_small_capitals_of_i_and_j(self):
        """ı and ȷ have small capitals of their own glyph, which are i's and j's point for point at the
        lowest, default and highest weight. In Katagami Serif's Italic, j's takes J's terminal and then
        the roman's drawing, so ȷ's must too."""
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        for key in MEMBERS:
            for name in (roman(key), italic(key)):
                with self.subTest(font=name), TTFont(ROOT / "fonts" / name) as font:
                    gsub, smcp = font["GSUB"].table, {}
                    for rec in gsub.FeatureList.FeatureRecord:
                        if rec.FeatureTag == "smcp":
                            for i in rec.Feature.LookupListIndex:
                                for st in gsub.LookupList.Lookup[i].SubTable:
                                    mapping = getattr(getattr(st, "ExtSubTable", st), "mapping", None) or {}
                                    smcp.update({k: v for k, v in mapping.items() if v.endswith(".smcp")})  # not i.smcp.TRK
                    cmap = font.getBestCmap()
                    for w in EXPECT[name][2]:
                        gs = font.getGlyphSet(location={"wght": w})
                        for dotless, dotted in ((0x0131, 0x0069), (0x0237, 0x006A)):
                            a, b = smcp[cmap[dotless]], smcp[cmap[dotted]]
                            pa, pb = DecomposingRecordingPen(gs), DecomposingRecordingPen(gs)
                            gs[a].draw(pa)
                            gs[b].draw(pb)
                            self.assertEqual((gs[a].width, pa.value), (gs[b].width, pb.value), f"fonts/{name}: {a} is not {b} at {w}")


class Clipping(unittest.TestCase):
    """tools/finish.py: each member's Windows clipping box holds every glyph at every master."""

    @classmethod
    def setUpClass(cls):
        try:
            import finish
        except (Exception, SystemExit) as error:
            raise unittest.SkipTest(f"tools/finish.py did not import here: {error!r}")
        cls.finish = finish

    def test_the_box_holds_every_master(self):
        for name in (n for n in EXPECT if not n.startswith("cjk/")):
            path = ROOT / "fonts" / name
            top, bottom = self.finish.master_extremes(path)
            with TTFont(path, lazy=True) as font:
                os2 = font["OS/2"]
                self.assertLessEqual(top, os2.usWinAscent, name)
                self.assertLessEqual(-bottom, os2.usWinDescent, name)

def main() -> int:
    bad = fonts() + documents() + tabular() + licenses() + metadata() + sources()
    for line in bad:
        print("FAIL", line, flush=True)
    print(f"fonts and documents: {len(EXPECT)} files checked, {len(bad)} mismatches", flush=True)
    tests = unittest.main(module=__name__, argv=[sys.argv[0]], exit=False).result
    return 0 if not bad and tests.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
