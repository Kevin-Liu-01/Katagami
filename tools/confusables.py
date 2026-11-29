#!/usr/bin/env python3
"""Score how alike the characters readers confuse are, in each member and in IBM Plex Sans.

    .venv/bin/python -B tools/confusables.py                      # the committed fonts against Plex Sans
    .venv/bin/python -B tools/confusables.py --json out.json      # and write every score
    .venv/bin/python -B tools/confusables.py --features sans=cv05,cv08    # with features on
    .venv/bin/python -B tools/confusables.py --font sans=build/sans/KatagamiSans-core[wght].ttf
    .venv/bin/python -B tools/confusables.py --density                    # em per character against Plex

Each string is shaped by HarfBuzz with the font's default features (and any
named with --features) at the weight, and rasterized by FreeType, unhinted, at
11 to 16 px and at 72 px. Both shapes of a pair share a baseline, and each is
placed so its centre of ink falls in the middle of the canvas, as
template-overlap models of letter confusion align letters, so a thin tail moves
a shape only as far as its ink weighs. The score is the overlap of the two
anti-aliased shapes: the sum over pixels of the smaller coverage over the sum of
the larger. 1 means the same pixels, and the lower the score, the easier the
two are to tell apart. A pair counts as worse than Plex when its mean at 11 to
16 px is more than MARGIN above Plex's at the same weight.

Plex Sans is set at Katagami's cap height (0.728 em against its 0.698), so the
comparison is of shapes and not of size. It draws 100 to 700, so Katagami's 800
and 900 are compared with its 700. It comes from google/fonts
(ofl/ibmplexsans/IBMPlexSans[wdth,wght].ttf, SIL OFL 1.1) and is read from
build/ref/plex/, which git ignores.

Cross-script homoglyphs (Latin I, Greek Ι, Cyrillic І) are meant to match and
are not scored.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import freetype
import numpy as np
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
PLEX = ROOT / "build/ref/plex/IBMPlexSans[wdth,wght].ttf"
MEMBERS = {
    "sans": ROOT / "fonts/sans/KatagamiSans[wght].ttf",
    "round": ROOT / "fonts/round/KatagamiRound[wght].ttf",
    "text": ROOT / "fonts/text/KatagamiText[wght].ttf",
    "serif": ROOT / "fonts/serif/KatagamiSerif[wght].ttf",
    "mono": ROOT / "fonts/mono/KatagamiMono[wght].ttf",
}
CAP = 1490 / 2048  # Katagami's cap height in em; Plex is scaled to it
UI_SIZES = (11, 12, 13, 14, 15, 16)
DISPLAY = 72
WEIGHTS = (100, 200, 300, 400, 500, 600, 700, 800, 900)
MARGIN = 0.03  # how far above Plex's score a pair may stand before it counts as worse

# Each group is a set of strings that readers mistake for one another; every
# pair within a group is scored.
GROUPS = [
    ("I l 1 | ! i j", ["I", "l", "1", "|", "!", "i", "j"]),
    ("O 0 o Q D", ["O", "0", "o", "Q", "D"]),
    ("S 5 s $", ["S", "5", "s", "$"]),
    ("Z 2 z", ["Z", "2", "z"]),
    ("B 8 3", ["B", "8", "3"]),
    ("G 6 C b", ["G", "6", "C", "b"]),
    ("g 9 q", ["g", "9", "q"]),
    ("rn m", ["rn", "m"]),
    ("cl d", ["cl", "d"]),
    ("vv w", ["vv", "w"]),
    ("u v", ["u", "v"]),
    ("' ` ’", ["'", "`", "’"]),
    ("- – — −", ["-", "–", "—", "−"]),
    (". , : ;", [".", ",", ":", ";"]),
]
PAIRS = [(g, a, b) for g, members in GROUPS for a, b in itertools.combinations(members, 2)]


class Face:
    """One font file at one weight, shaped by HarfBuzz and drawn by FreeType."""

    def __init__(self, path: Path, features: dict | None = None, scale: float = 1.0, fixed: dict | None = None):
        self.path = path
        self.features = features or {}
        self.scale = scale  # font size multiplier, so Plex stands at Katagami's cap height
        self.fixed = fixed or {}  # axis values held at every size, such as Cal Sans's GEOM
        self.ft = freetype.Face(str(path))
        blob = hb.Blob.from_file_path(str(path))
        self.hb = hb.Font(hb.Face(blob))
        self.upem = self.ft.units_per_EM
        info = self.ft.get_variation_info().axes if self.ft.has_multiple_masters else []
        self.axes = [a.tag for a in info]
        self.defaults = [a.default for a in info]
        self.ranges = {a.tag: (a.minimum, a.maximum) for a in info}
        self.top = self.ranges.get("wght", (400, 400))[1]
        self._cache = {}

    def at(self, weight: int, px: float | None = None) -> int:
        """Set the weight, the fixed axes and, where the font has an optical size axis, the optical
        size a browser sets with font-optical-sizing: auto, which is the font size in CSS px."""
        w = min(weight, self.top)
        if self.axes:
            loc = dict(zip(self.axes, self.defaults)) | self.fixed | {"wght": w}
            if px is not None and "opsz" in self.ranges and "opsz" not in self.fixed:
                lo, hi = self.ranges["opsz"]
                loc["opsz"] = min(max(px, lo), hi)
            self.ft.set_var_design_coords([loc[tag] for tag in self.axes])
            self.hb.set_variations(loc)
        return w

    def shape(self, text: str):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, self.features)
        glyphs, x = [], 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            glyphs.append((info.codepoint, x + pos.x_offset, pos.y_offset))
            x += pos.x_advance
        return glyphs, x

    def _draw(self, glyphs, size: float, shift: float, w: int, h: int, base: int) -> np.ndarray:
        """Coverage of shaped `glyphs` at `size` px, the run's origin `shift` px from the left."""
        k = size / self.upem
        canvas = np.zeros((h, w), np.float32)
        self.ft.set_char_size(int(round(size * 64)), 0, 72, 72)
        for gid, gx, gy in glyphs:
            x = shift + gx * k
            ix = int(np.floor(x))
            self.ft.set_transform(freetype.Matrix(0x10000, 0, 0, 0x10000),
                                  freetype.Vector(int(round((x - ix) * 64)), int(round(gy * k * 64))))
            self.ft.load_glyph(gid, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_NO_BITMAP | freetype.FT_LOAD_RENDER)
            bm = self.ft.glyph.bitmap
            if not bm.rows or not bm.width:
                continue
            a = np.array(bm.buffer, np.float32).reshape(bm.rows, bm.pitch)[:, : bm.width] / 255.0
            top = base - self.ft.glyph.bitmap_top
            left = ix + self.ft.glyph.bitmap_left
            r0, c0 = max(top, 0), max(left, 0)
            r1, c1 = min(top + bm.rows, h), min(left + bm.width, w)
            if r0 < r1 and c0 < c1:
                canvas[r0:r1, c0:c1] += a[r0 - top: r1 - top, c0 - left: c1 - left]
        return np.clip(canvas, 0, 1)

    def centre(self, text: str, weight: int, px: float | None = None) -> float:
        """The run's centre of ink, in em from its origin, measured on a 256 px rendering of the
        forms the font draws at `px`."""
        key = ("centre", text, weight, px if "opsz" in self.ranges else None)
        if key not in self._cache:
            self.at(weight, px)
            glyphs, advance = self.shape(text)
            size = 256 * self.scale
            w = int(advance / self.upem * size + 2 * size)
            ink = self._draw(glyphs, size, size, w, int(size * 2), int(size * 1.4)).sum(axis=0)
            total = ink.sum()
            self._cache[key] = (float((ink * np.arange(w)).sum() / total) - size) / size if total else 0.0
        return self._cache[key]

    def render(self, text: str, weight: int, px: float) -> np.ndarray:
        """Coverage of `text` at `px`, on a canvas 4 px wide per px of size, its centre of ink in the middle."""
        key = (text, weight, px)
        if key not in self._cache:
            centre = self.centre(text, weight, px)
            self.at(weight, px)
            glyphs, _ = self.shape(text)
            size = px * self.scale
            w, h = int(px * 4), int(px * 2)
            self._cache[key] = self._draw(glyphs, size, w / 2 - centre * size, w, h, int(px * 1.4))
        return self._cache[key]


def overlap(a: np.ndarray, b: np.ndarray) -> float:
    big = np.maximum(a, b).sum()
    return float(np.minimum(a, b).sum() / big) if big else 1.0


def score(face: Face, weight: int) -> dict:
    """{(group, a, b): (mean over the UI sizes, display)} at one weight."""
    out = {}
    for g, a, b in PAIRS:
        ui = [overlap(face.render(a, weight, px), face.render(b, weight, px)) for px in UI_SIZES]
        out[(g, a, b)] = (sum(ui) / len(ui), overlap(face.render(a, weight, DISPLAY), face.render(b, weight, DISPLAY)))
    return out


def plex_face() -> Face:
    if not PLEX.exists():
        sys.exit(f"{PLEX} is missing: download ofl/ibmplexsans/IBMPlexSans[wdth,wght].ttf from github.com/google/fonts into build/ref/plex/")
    ft = freetype.Face(str(PLEX))
    from fontTools.ttLib import TTFont
    cap = TTFont(PLEX)["OS/2"].sCapHeight / ft.units_per_EM
    return Face(PLEX, scale=CAP / cap)


def parse_features(items) -> dict:
    out = {}
    for item in items or []:
        member, _, tags = item.partition("=")
        out[member] = {t: True for t in tags.split(",") if t}
    return out


def audit(members, weights, features, paths=None) -> dict:
    """{label: {weight: {pair: (ui, display)}}} for Plex and each member, read
    from fonts/ or from `paths` ({member: font file})."""
    plex = plex_face()
    results = {"plex": {w: score(plex, w) for w in weights}}
    for m in members:
        face = Face((paths or {}).get(m, MEMBERS[m]), features.get(m))
        results[m] = {w: score(face, w) for w in weights}
    return results


def worse_than_plex(results, member, margin=MARGIN):
    """Pairs whose UI score exceeds Plex's at the same weight by more than `margin`, worst first."""
    rows = []
    for w, pairs in results[member].items():
        plex = results["plex"][min(w, 700)]
        for pair, (ui, _) in pairs.items():
            if ui > plex[pair][0] + margin:
                rows.append((ui - plex[pair][0], w, pair, ui, plex[pair][0]))
    return sorted(rows, reverse=True)


def table(results, weight) -> str:
    labels = list(results)
    lines = ["| Pair | " + " | ".join(labels) + " |", "|---|" + "---|" * len(labels)]
    for g, a, b in PAIRS:
        cells = []
        plex = results["plex"][min(weight, 700)][(g, a, b)][0]
        for label in labels:
            ui = results[label][weight][(g, a, b)][0]
            mark = " **" if label != "plex" and ui > plex + MARGIN else ""
            cells.append(f"{ui:.2f}{mark}")
        lines.append(f"| {a} {b} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


# Density: strings an ERP screen sets, and the alphabet, measured at one cap height.
UI_STRINGS = [
    "Invoice INV-2026-011470",
    "Purchase order PO-88134 · Approved",
    "Qty 1,250 · Unit price $14.80 · Total $18,500.00",
    "Customer ID CL-1I0O-7741",
    "Illinois Lumber & Millwork LLC",
    "Ship to: 1180 W. Fillmore St, Building 11",
    "Item SKU 4410-BLK-XL  In stock 1,118",
    "Last modified 11/29/2026 14:07 by j.williams",
]
ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def width(face: Face, text: str, weight: int, px: float = 13) -> float:
    """Advance of the shaped text in em at Katagami's cap height (Plex scaled to it), at `px`."""
    face.at(weight, px)
    _, advance = face.shape(text)
    return advance / face.upem * face.scale


def density(members, weight, features, paths=None) -> dict:
    """{label: {"alphabet": em per character, "ui": em per character, string: em}} at one weight."""
    faces = {"plex": plex_face()} | {m: Face((paths or {}).get(m, MEMBERS[m]), features.get(m)) for m in members}
    out = {}
    for label, face in faces.items():
        row = {s: width(face, s, weight) for s in UI_STRINGS}
        row["alphabet"] = width(face, ALPHABET, weight) / len(ALPHABET)
        row["ui"] = sum(row[s] for s in UI_STRINGS) / sum(len(s) for s in UI_STRINGS)
        out[label] = row
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("members", nargs="*", default=list(MEMBERS))
    ap.add_argument("--weights", default="100,400,700,900")
    ap.add_argument("--features", action="append", help="member=tag,tag: features to turn on in that member")
    ap.add_argument("--font", action="append", help="member=path: read that member from another file, such as a core build")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--density", action="store_true", help="print em per character against Plex instead of scores")
    args = ap.parse_args()
    weights = tuple(int(w) for w in args.weights.split(","))
    paths = {m: Path(p) for m, _, p in (item.partition("=") for item in args.font or [])}
    if args.density:
        for w in weights:
            rows = density(args.members, w, parse_features(args.features), paths)
            plex = rows["plex"]
            print(f"\n## {w}: em per character at Katagami's cap height (Plex scaled to it)\n")
            for label, row in rows.items():
                print(f"{label:6} UI strings {row['ui']:.4f} ({row['ui'] / plex['ui']:.3f} of Plex)  "
                      f"alphabet {row['alphabet']:.4f} ({row['alphabet'] / plex['alphabet']:.3f})")
        return
    results = audit(args.members, weights, parse_features(args.features), paths)
    for w in weights:
        print(f"\n## {w}: mean overlap at 11 to 16 px (** = more than {MARGIN} above Plex at {min(w, 700)})\n")
        print(table(results, w))
    for m in args.members:
        rows = worse_than_plex(results, m)
        print(f"\n{m}: {len(rows)} pair-weights worse than Plex")
        for d, w, (g, a, b), ui, p in rows[:40]:
            print(f"  {a!r:6} {b!r:6} @{w}: {ui:.3f} vs Plex {p:.3f} (+{d:.3f})")
    if args.json:
        args.json.write_text(json.dumps(
            {label: {str(w): {f"{a} {b}": [round(u, 4), round(d, 4)] for (g, a, b), (u, d) in pairs.items()}
                     for w, pairs in by_w.items()} for label, by_w in results.items()}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
