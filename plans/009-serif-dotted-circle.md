# Plan 009: Katagami Serif's dotted circle is sized from the stem as it stood before the serifs

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**: `git diff --stat b648dbb..HEAD -- tools/build_sans.py tools/kerf_build/fontops.py SPEC.md fonts/serif`
> If any of these changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P2
- **Effort**: S for the code. The Serif rebuild takes over 3 hours of machine time, and a proof waits for Kevin.
- **Risk**: LOW
- **Depends on**: `plans/011-pin-and-declare-build-inputs.md` should land first, so the rebuild uses pinned inputs. It is not a hard requirement, because Step 9 catches an input that moved.
- **Category**: bug
- **Repository**: `Kevin-Liu-01/Katagami` (public), local checkout `~/repos/Katagami`
- **Planned at**: commit `b648dbb`, 2026-11-09

## Why this matters

Every Katagami file has U+25CC DOTTED CIRCLE, the glyph a shaping engine puts under a mark that has no base. Its dots are sized from the member's stem. In Katagami Serif the build measures that stem on the dotless i after the serifs are cut, so it measures the serifs too. In the shipped 1.2 files the dots run backwards, heaviest at Thin and lightest at Black, and the ring is shorter than the x-height at every weight. Serif Italic takes the roman's circle and has the same fault. The fix is a few lines, but it changes a shipped glyph, so Kevin approves a proof before the font files are committed.

## Current state

All paths are relative to the repository root.

- `tools/build_sans.py` turns Inter's masters into a member's masters. `transform()` runs every step in order. `dotted_circle()` draws U+25CC last.
- `tools/kerf_build/fontops.py` holds `stem()`, `dot_size()` and `draw_dotted_circle()`.
- `tools/build_world.py` merges the 28 Noto scripts and seats their marks on Katagami's circle.
- `fonts/serif/KatagamiSerif[wght].ttf` and `fonts/serif/KatagamiSerif-Italic[wght].ttf` are the two shipped files this plan rebuilds.

The function at fault, `tools/build_sans.py:2121-2131`:

```python
def dotted_circle(fonts) -> None:
    """U+25CC DOTTED CIRCLE, drawn after every transform so none reshapes its
    dots: a ring as tall as the x-height, spaced as o is, its dots sized from
    each master's stem (fontops.draw_dotted_circle)."""
    sw_ref = stem(fonts["Regular"])
    anchors = dotted_circle_anchors(fonts["Regular"])
    for f in fonts.values():
        o = f["o"]
        b = o.getBounds(f)
        d = f.info.xHeight
        draw_dotted_circle(f, dot_size(stem(f), sw_ref), d, d + b.xMin + (o.width - b.xMax), anchors)
```

`stem()` is the ink width of the dotless i, `tools/kerf_build/fontops.py:78-82`:

```python
def stem(font: ufoLib2.Font) -> float:
    """Lowercase vertical stem thickness, read from the ink width of the dotless i,
    which is a plain stem in every member (Katagami Text's l has a tail)."""
    b = font["idotless" if "idotless" in font else "l"].getBounds(font)
    return b.xMax - b.xMin
```

The order inside `transform()`, `tools/build_sans.py:2193-2212`. The serifs are cut at line 2199, the outlines are scaled at line 2209, and the circle is drawn at line 2212:

```python
    if p.serif_reach:
        ...
        cut_serifs(fonts, plan, p.serif_reach, p.serif_depth, p.serif_head, p.serif_beak)
    straighten_q(fonts)
    small_caps(fonts)
    ...
    scale_outlines(fonts, p.scale)
    if not italic:
        # the Italic takes both from the roman (romanize), so they are the roman's slanted
        dotted_circle(fonts)
```

`cut_serifs` already keeps the true stem of each master before it cuts, `tools/build_sans.py:1332` and `:1462-1464`:

```python
SERIF_STEM_KEY = "com.kerf.serifStem"  # a master's stem before its serifs, which stem() would measure with them
...
        sw = stem(f)
        cap_ink = f["I"].getBounds(f)
        f.lib[SERIF_STEM_KEY], f.lib[SERIF_CAP_STEM_KEY] = sw, cap_ink.xMax - cap_ink.xMin  # the small capitals' stems
```

`small_caps` reads it the right way, `tools/build_sans.py:654`: `lc_stem = f.lib.get(SERIF_STEM_KEY, stem(f))`. `dotted_circle` does not.

One more fact decides the shape of the fix. `scale_outlines` (`tools/build_sans.py:834-856`) scales points, anchors, components, advances, kerning and the x-height. It does not scale values in `f.lib`. The Serif profile inherits `scale=0.96` from Text (`tools/kerf_build/profiles.py:126` and `:136-146`). So at line 2212 the kept stem is still in the units before scaling, and it must be multiplied by `p.scale`.

The dot and ring arithmetic, `tools/kerf_build/fontops.py:523-525` and `:576-579`:

```python
def dot_size(stem_w: float, stem_regular: float) -> float:
    return DOT_SHARE * stem_regular * (stem_w / stem_regular) ** DOT_POWER      # 0.7 and 0.5
...
    ring = diameter / 2 - dot / 2
    spacing = 2 * ring * math.sin(math.pi / DOTS)
    r = min(dot, (1 - DOT_GAP) * spacing) / 2                                    # DOT_GAP is 0.3
```

A dot that is too large is capped at `r`, but `ring` was already set from the uncapped `dot`. That is why the ring shrinks as well.

Measured in the committed 1.2 files with the script in Step 1:

| File | Weight | Dot width | Ring height | x-height | Dotless i ink width |
|---|---|---|---|---|---|
| Text roman (correct) | 100, 400, 900 | 61, 121, 181 | 1020, 1020, 1020 | 1020 | 44, 173, 386 |
| Serif roman | 100, 400, 900 | 171, 150, 136 | 956, 844, 762 | 1020 | 239, 467, 680 |
| Serif Italic | 100, 400, 900 | 182, 161, 145 | 956, 844, 762 | 1020 | 311, 488, 702 |

`SPEC.md:272` states the intent: "It is ten round dots on a ring whose outside is as tall as the x-height" and "A dot is 0.7 of the Regular stem across at Regular and grows with each master's stem to the power 0.5, so Thin's dots are light and Black's keep white between them."

Why the fix is local to `dotted_circle` and `stem()` itself stays as it is:

- Three callers of `stem()` run after `cut_serifs`. `small_caps` (line 654) already reads the key. `soften_vertices` (line 2080) returns at line 2074 for Serif, whose corner radius is 0. `dotted_circle` (lines 2125 and 2131) is the one at fault.
- Every other caller runs before the serifs are cut or inside `cut_serifs` before it cuts: `shape_curves`, `redraw_tails`, `slant_t`, `level_terminals`, `plan_serifs`, `fit_serifs`, `_dots`, `_ink_side` through `plan_terminals`, `f_crossbar_overhang`, `adjust_widths` and `missing.py`.
- A `stem()` that read the key would return a value in the wrong units after `scale_outlines`.

What the fix reaches:

- The Italic does not draw its own circle (`if not italic:`). `build(p, italic=True)` runs the roman's `transform(p)` again and `romanize` copies the roman's glyph, which is then slanted. One code change fixes both files.
- Sans, Round and Text have no `SERIF_STEM_KEY`, so they keep `stem(f)` and do not change. Mono draws its own circle from Sans's masters (`tools/build_mono.py:527-559`). The CJK companions use Sans's Latin.
- The circle's own anchors come from the letter o and the x-height, not from the dot, so Latin, Greek and Cyrillic marks do not move. Its advance does not change either.
- `tools/build_world.py:410-446` (`seat_dotted_circle`) scales Noto's mark positions to the box of Katagami's circle. That box grows from 844 to 1020 units at Regular, so the merged scripts' marks on the circle move outward. This is expected and correct.

Kevin's decided rulings, which this plan must not disturb: each Italic glyph is its roman slanted, the Serif of 2026-10-27 is approved, the g tail and Text's double-storey a stay, there is no flat-topped t, and the 28 merged scripts stay Noto-derived for now. Any glyph or design change needs Kevin's approval on a proof before it ships.

## Environment

- Work in a new git worktree on branch `advisor/009-serif-dotted-circle`. Never edit the main checkout at `~/repos/Katagami`.
- A fresh worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery unless a step says so and Kevin has given the go-ahead that step asks for. They take 15 minutes to over 3 hours.
- Before any build, check that `df -h /System/Volumes/Data` shows at least 30 GB free, and tell the operator if it does not.
- Any site generator run from a fonts worktree needs `KATAGAMI_SITE=<absolute path of a Katagami-Website worktree>`. This plan runs none.
- Do not push, deploy or open a pull request.
- `build/` is gitignored. Keep every script and scratch file of this plan in `build/advisor-009/`.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Python | `~/repos/Katagami/.venv/bin/python -B` (called `$PY` below) | runs with fontTools, ufoLib2, uharfbuzz and drawbot_skia |
| Syntax check | `$PY -c "import ast; ast.parse(open('tools/build_sans.py').read())"` | exit 0, no output |
| Measure | `$PY build/advisor-009/measure.py <ttf>...` | the table in Step 1 or Step 8 |
| Harness | `$PY build/advisor-009/harness.py` | the lines in Step 2 or Step 3 |
| Rebuild (Step 7 only) | `tools/build.sh serif` | the log ends with `KatagamiSerif-Italic[wght].ttf: finished` |

## Scope

**In scope** (the only files you should modify):
- `tools/build_sans.py`, only `dotted_circle` and its one call in `transform`
- `SPEC.md`, one added pair of sentences in the "Dotted circle" section
- `tools/check.py`, one added test class, and only if that file exists (see Test plan)
- `fonts/serif/KatagamiSerif[wght].ttf` and `fonts/serif/KatagamiSerif-Italic[wght].ttf`, rebuilt, and committed only after Kevin approves the proof

**Out of scope** (do NOT touch, even though they look related):
- `stem()`, `dot_size()`, `draw_dotted_circle()` and the `DOT_*` constants in `tools/kerf_build/fontops.py`. They are correct, and every member uses them.
- `tools/build_world.py`. The merged marks follow the circle on their own.
- Every font outside `fonts/serif/`.
- `VERSION` in `tools/kerf_build/fontops.py`, the README, the website and the release. See Maintenance notes.

## Git workflow

- Branch: `advisor/009-serif-dotted-circle`
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. Messages start with `Code:`, `Docs:` or `Fonts:`, for example "Code: the script merge compares the core's axis map with the merged font's at avar's precision". Code, docs and font binaries go in three separate commits, as the 1.2 release did (`2b22a51`, `0fae3a0`, `b648dbb`).
- Stage by explicit path. Never use `git add -A`, because Step 7 leaves an untracked `.venv` link in the worktree.
- Do NOT push or open a PR unless the operator instructed it.

## Steps

### Step 1: Measure the committed files

Save this as `build/advisor-009/measure.py`:

```python
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

for path in sys.argv[1:]:
    f = TTFont(path)
    cmap = f.getBestCmap()
    print(path)
    for w in (100, 400, 900):
        gs = f.getGlyphSet(location={"wght": w})
        rec = DecomposingRecordingPen(gs)
        gs[cmap[0x25CC]].draw(rec)
        xs, dots = [], []
        for op, args in rec.value:
            if op == "moveTo":
                xs = [args[0][0]]
            elif op in ("lineTo", "qCurveTo", "curveTo"):
                xs += [p[0] for p in args if p]
            elif op in ("closePath", "endPath"):
                dots.append(max(xs) - min(xs))
        ring, i, x = BoundsPen(gs), BoundsPen(gs), BoundsPen(gs)
        gs[cmap[0x25CC]].draw(ring)
        gs[cmap[0x131]].draw(i)
        gs[cmap[ord("x")]].draw(x)
        print(f"  wght {w}: {len(dots)} dots, dot width {round(max(dots))}, ring height {round(ring.bounds[3] - ring.bounds[1])}, "
              f"x-height {round(x.bounds[3])}, dotless i ink width {round(i.bounds[2] - i.bounds[0])}")
```

**Verify**: `$PY build/advisor-009/measure.py "fonts/text/KatagamiText[wght].ttf" "fonts/serif/KatagamiSerif[wght].ttf" "fonts/serif/KatagamiSerif-Italic[wght].ttf"` prints, within a few seconds, the nine rows of the table in "Current state". Every row reports 10 dots.

### Step 2: Run the harness against the unchanged code

The harness builds three tiny masters in memory and calls `dotted_circle` on them. It needs no build. Save it as `build/advisor-009/harness.py`:

```python
import inspect, sys
sys.path.insert(0, "tools")
import ufoLib2
import build_sans as B

def master(serifed_i, kept_stem):
    f = ufoLib2.Font()
    f.info.unitsPerEm, f.info.xHeight = 2048, 1020
    def box(name, x0, x1, width):
        g = f.newGlyph(name)
        g.width = width
        c = ufoLib2.objects.Contour()
        for x, y in ((x0, 0), (x1, 0), (x1, 1020), (x0, 1020)):
            c.points.append(ufoLib2.objects.Point(x, y, "line"))
        g.appendContour(c)
    box("idotless", 60, 60 + serifed_i, serifed_i + 120)  # the i as stem() sees it
    box("o", 80, 1080, 1160)
    if kept_stem is not None:
        f.lib[B.SERIF_STEM_KEY] = kept_stem  # what cut_serifs keeps, before scale_outlines
    return f

args = (0.96,) if "scale" in inspect.signature(B.dotted_circle).parameters else ()
cases = {"serif-like": {"Thin": master(239, 44 / 0.96), "Regular": master(467, 173 / 0.96), "Black": master(680, 386 / 0.96)},
         "text-like": {"Thin": master(44, None), "Regular": master(173, None), "Black": master(386, None)}}
for label, fonts in cases.items():
    B.dotted_circle(fonts, *args)
    for style, f in fonts.items():
        g = f["uni25CC"]
        b = g.getBounds(f)
        xs = [p.x for p in g.contours[0].points]
        print(f"{label} {style}: dot {max(xs) - min(xs):.0f}, ring height {b.yMax - b.yMin:.0f}")
```

**Verify**: `$PY build/advisor-009/harness.py` prints these six lines. The first three reproduce the fault.

```
serif-like Thin: dot 170, ring height 956
serif-like Regular: dot 150, ring height 843
serif-like Black: dot 135, ring height 761
text-like Thin: dot 61, ring height 1020
text-like Regular: dot 121, ring height 1020
text-like Black: dot 181, ring height 1020
```

### Step 3: Read the kept stem in `dotted_circle`

In `tools/build_sans.py`, replace the whole `dotted_circle` function with:

```python
def dotted_circle(fonts, scale: float = 1.0) -> None:
    """U+25CC DOTTED CIRCLE, drawn after every transform so none reshapes its
    dots: a ring as tall as the x-height, spaced as o is, its dots sized from
    each master's stem (fontops.draw_dotted_circle). In Katagami Serif the
    stem is the one cut_serifs kept from before the serifs (SERIF_STEM_KEY),
    which stem() would measure with them. cut_serifs runs before
    scale_outlines, so the kept stem is brought to the outlines' size by
    `scale`, the profile's scale."""
    def plain_stem(f) -> float:
        return f.lib[SERIF_STEM_KEY] * scale if SERIF_STEM_KEY in f.lib else stem(f)
    sw_ref = plain_stem(fonts["Regular"])
    anchors = dotted_circle_anchors(fonts["Regular"])
    for f in fonts.values():
        o = f["o"]
        b = o.getBounds(f)
        d = f.info.xHeight
        draw_dotted_circle(f, dot_size(plain_stem(f), sw_ref), d, d + b.xMin + (o.width - b.xMax), anchors)
```

In `transform`, change the call `dotted_circle(fonts)` to `dotted_circle(fonts, p.scale)`. Change nothing else.

**Verify**:
- `$PY -c "import ast; ast.parse(open('tools/build_sans.py').read())"` exits 0.
- `rg -n "dotted_circle\(fonts" tools/build_sans.py` shows exactly two lines, the definition `def dotted_circle(fonts, scale: float = 1.0)` and the call `dotted_circle(fonts, p.scale)`.
- `$PY build/advisor-009/harness.py` now prints `dot 61`, `dot 121` and `dot 181` with `ring height 1020` for the serif-like masters, and the three text-like lines are unchanged.

### Step 4: Record the correction in SPEC.md

In `SPEC.md`, in the "Dotted circle" section, find the sentence `The Italics take the roman's, slanted.` at the end of the first paragraph. Add these two sentences directly after it, in the same paragraph:

> In Katagami Serif the stem is measured as it stood before the serifs were cut. Through version 1.2 it was measured on ı with its serifs, so Thin's dots were the heaviest, Black's the lightest and the ring stood lower than the x-height.

**Verify**: `rg -c "stem is measured as it stood before the serifs were cut" SPEC.md` prints `1`.

### Step 5: Commit the code and the docs

Make two commits, each staged by explicit path:

- `tools/build_sans.py` with the message `Code: Serif's dotted circle takes its dots from the stem before the serifs`
- `SPEC.md` with the message `Docs: SPEC says Serif's dotted circle is sized from the stem before the serifs`

**Verify**: `git status --short` prints nothing, and `git log --oneline -2` shows the two messages.

### Step 6: STOP and ask Kevin for the go-ahead to rebuild

Report that the code is committed and the harness passes. Ask Kevin for a go-ahead to run `tools/build.sh serif` in this worktree. Tell him it rebuilds the Serif roman and Italic, takes over 3 hours, and writes only inside this worktree. Mention whether `plans/011-pin-and-declare-build-inputs.md` has landed. Do not continue without his yes.

### Step 7: Rebuild Katagami Serif

After the go-ahead, and after `df -h /System/Volumes/Data` shows at least 30 GB free:

```bash
ln -s ~/repos/Katagami/.venv .venv
cp -R ~/repos/Katagami/vendor vendor
mkdir -p build/advisor-009
nohup tools/build.sh serif > build/advisor-009/build.log 2>&1 &
echo $! > build/advisor-009/build.pid
```

`.venv` is a link, so the build uses the environment that exists today. `vendor` is a copy, because `build.sh` may add files to it. `build.sh` converts Inter's sources into `build/ufo` itself when that folder is missing. Start only one copy. Do not edit any file under `tools/` while it runs. Wait until the process has exited. If you must stop it, kill only the PID in `build/advisor-009/build.pid` after reading `ps -o pid,command -p <pid>`.

**Verify**:
- `ps -p "$(cat build/advisor-009/build.pid)"` lists no process.
- `tail -2 build/advisor-009/build.log` ends with `fonts/serif/KatagamiSerif-Italic[wght].ttf: finished`.
- `git status --short` shows the two files in `fonts/serif/` as modified and `.venv` as untracked, and nothing else.

### Step 8: Measure the rebuilt files

**Verify**: `$PY build/advisor-009/measure.py "fonts/serif/KatagamiSerif[wght].ttf" "fonts/serif/KatagamiSerif-Italic[wght].ttf"` shows all of the following.
- Ring height 1020 at 100, 400 and 900 in both files.
- Roman dot widths within 2 units of 61, 121 and 181.
- Italic dot widths that rise from Thin to Black and sit within 3 units of 65, 129 and 193. The slant widens each dot's outline box by about 6.5 percent.
- Dotless i ink widths unchanged from Step 1.

### Step 9: Prove that nothing else changed

Extract the old files and save the comparison script.

```bash
mkdir -p build/advisor-009/old
git show "HEAD:fonts/serif/KatagamiSerif[wght].ttf" > "build/advisor-009/old/KatagamiSerif[wght].ttf"
git show "HEAD:fonts/serif/KatagamiSerif-Italic[wght].ttf" > "build/advisor-009/old/KatagamiSerif-Italic[wght].ttf"
```

Save this as `build/advisor-009/compare.py`:

```python
"""compare.py OLD NEW: what a rebuild of one Katagami Serif file changed."""
import io, sys, unicodedata
import uharfbuzz as hb
from fontTools.ttLib import TTFont

old, new = TTFont(sys.argv[1]), TTFont(sys.argv[2])
bad = []
tags = sorted((set(old.keys()) | set(new.keys())) - {"GlyphOrder"})
raw = [t for t in tags if t not in old or t not in new or old.reader[t] != new.reader[t]]
print("tables whose bytes differ:", " ".join(raw) or "none")
order = old.getGlyphOrder()
if order != new.getGlyphOrder():
    sys.exit("the glyph order differs: STOP")

def xml(font, tag):
    buf = io.StringIO()
    font.saveXML(buf, tables=[tag])
    return buf.getvalue().splitlines()

EXPECTED = {"GDEF", "GPOS", "glyf", "gvar", "head", "hmtx", "loca"}
for tag in raw:
    if tag in EXPECTED:
        continue
    a, b = xml(old, tag), xml(new, tag)
    lines = [(x.strip(), y.strip()) for x, y in zip(a, b) if x != y]
    if len(a) != len(b) or lines:
        print(f"{tag}: the content differs, for example {lines[:6]}")
        bad.append(tag)
    else:
        print(f"{tag}: the same content in other bytes")

dc = old.getBestCmap()[0x25CC]
go, gn, vo, vn = old["glyf"], new["glyf"], old["gvar"].variations, new["gvar"].variations
changed = []
for name in order:
    a, b = go[name].getCoordinates(go), gn[name].getCoordinates(gn)
    if [list(x) for x in a] != [list(x) for x in b] or vo.get(name, []) != vn.get(name, []):
        changed.append(name)
print(f"glyphs whose outline or variations differ: {len(changed)} {changed[:20]}")
if changed != [dc]:
    bad.append("outlines")

ho, hn = old["hmtx"].metrics, new["hmtx"].metrics
advances = [n for n in order if ho[n][0] != hn[n][0]]
bearings = [n for n in order if ho[n][1] != hn[n][1]]
print(f"advances that differ: {len(advances)} {advances[:20]}")
print(f"left side bearings that differ: {len(bearings)} {bearings[:20]}")
if advances or [n for n in bearings if n != dc]:
    bad.append("metrics")

fo, fn = (hb.Font(hb.Face(hb.Blob.from_file_path(p))) for p in sys.argv[1:3])
def shape(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [(i.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

chars = sorted(old.getBestCmap())
marks = [c for c in chars if unicodedata.category(chr(c)).startswith("M")]
letters = [c for c in chars if c not in set(marks)]
OWN_MARKS = [(0x0300, 0x036F), (0x0483, 0x0489), (0x1AB0, 0x1AFF), (0x1DC0, 0x1DFF), (0x20D0, 0x20FF), (0xFE20, 0xFE2F)]
alone, on_circle = set(), set()
for w in (100, 400, 900):
    fo.set_variations({"wght": w})
    fn.set_variations({"wght": w})
    alone |= {c for c in letters if shape(fo, chr(c)) != shape(fn, chr(c))}
    on_circle |= {c for c in marks if shape(fo, "◌" + chr(c)) != shape(fn, "◌" + chr(c))}
own = sorted(c for c in on_circle if any(lo <= c <= hi for lo, hi in OWN_MARKS))
print(f"characters that shape differently alone: {len(alone)} {[f'U+{c:04X}' for c in sorted(alone)[:20]]}")
print(f"marks that sit differently on the dotted circle: {len(on_circle)} of {len(marks)}")
print(f"Latin, Greek and Cyrillic marks among them: {len(own)} {[f'U+{c:04X}' for c in own[:20]]}")
if alone or own:
    bad.append("shaping")
print("UNEXPECTED: " + ", ".join(bad) if bad else "OK: only the dotted circle and the marks that sit on it changed")
sys.exit(1 if bad else 0)
```

Run it once for the roman and once for the Italic, old file first. Each run takes about 4 minutes, most of it in the glyph-by-glyph pass. Run one at a time.

**Verify**: both runs end with `OK: only the dotted circle and the marks that sit on it changed` and exit 0. In detail, the expected output is this.
- The tables whose bytes differ are a subset of `GDEF GPOS glyf gvar head hmtx loca`. If the code of `plans/015-windows-clipping-box-all-masters.md` is already in this branch, `OS/2` and `MVAR` also differ. `usWinAscent` and `usWinDescent` change, and the `MVAR` record `hcla` is gone. The script then reports `UNEXPECTED: MVAR, OS/2`. That one case is acceptable. Say so in your report.
- Exactly one glyph differs in outline, `uni25CC`.
- No advance differs. At most the left side bearing of `uni25CC` differs.
- No letter shapes differently alone. Some marks of the merged scripts sit differently on the circle, and none of Katagami's own marks does.

### Step 10: Draw the proof, then STOP for Kevin's approval

Save this as `build/advisor-009/proof.py`:

```python
import sys
from drawbot_skia.drawing import Drawing

LABEL = "fonts/sans/KatagamiSans[wght].ttf"
ROWS = [("1.2 roman", "build/advisor-009/old/KatagamiSerif[wght].ttf"), ("new roman", "fonts/serif/KatagamiSerif[wght].ttf"),
        ("1.2 Italic", "build/advisor-009/old/KatagamiSerif-Italic[wght].ttf"), ("new Italic", "fonts/serif/KatagamiSerif-Italic[wght].ttf"),
        ("Text, for reference", "fonts/text/KatagamiText[wght].ttf")]
# alone, under an acute, two Devanagari vowel signs, a Tibetan vowel sign, a Thai vowel, an Arabic kasra, and between two o
SAMPLES = ["◌", "◌́", "◌ि", "◌ु", "◌ུ", "◌ั", "◌ِ", "o◌o"]
INK, PAPER, MUTED = (0.07, 0.07, 0.08), (0.97, 0.965, 0.95), (0.55, 0.55, 0.55)
size, col, left, rowh = 150, 250, 340, 230
weights = (100, 400, 900)
width, height = left + col * len(SAMPLES) + 60, 120 + rowh * len(weights) * len(ROWS)
db = Drawing()
db.newPage(width, height)
db.fill(*PAPER)
db.rect(0, 0, width, height)
y = height - 60 - size
for w in weights:
    for label, path in ROWS:
        db.fill(*MUTED)
        db.font(LABEL, 24)
        db.fontVariations(wght=400)
        db.text(f"{label} {w}", (40, y + 40))
        db.fill(*INK)
        db.font(path, size)
        db.fontVariations(wght=w)
        for i, s in enumerate(SAMPLES):
            db.text(s, (left + col * i, y))
        y -= rowh
db.saveImage(sys.argv[1])
print(sys.argv[1])
```

Run `$PY build/advisor-009/proof.py build/advisor-009/dotted-circle-proof.png`.

**Verify**: the command prints the path, and `ls -l build/advisor-009/dotted-circle-proof.png` shows a file larger than 50 KB. Open the image yourself and confirm it has 15 rows and 8 columns of circles.

Then STOP. Send Kevin the image path and the outputs of Steps 8 and 9. Ask him two things: whether he approves the new circle, and whether the two font files should be committed now, while the version is still 1.200, or held for the next release. Do not commit a font file without his yes.

### Step 11: Commit the fonts and clean up

Only after Kevin approves and asks for the commit:

```bash
git add "fonts/serif/KatagamiSerif[wght].ttf" "fonts/serif/KatagamiSerif-Italic[wght].ttf"
git diff --cached --stat
git commit -m "Fonts: Katagami Serif's dotted circle, with its dots sized from the stem before the serifs"
rm .venv
rm -rf vendor build
```

Copy the proof image out of `build/` first if Kevin wants to keep it. If Kevin holds the fonts for the next release, skip the commit, keep the worktree and say so in the index.

**Verify**: `git status --short` prints nothing, and `git log --oneline -3` shows the `Fonts:`, `Docs:` and `Code:` commits.

## Test plan

- The repository has no test suite at `b648dbb`. The harness of Step 2 is the regression test for this bug. It fails before Step 3 in the sense that it prints the faulty numbers, and it prints 61, 121 and 181 with a ring of 1020 after it.
- If `plans/006-one-command-checks.md` has landed, `tools/check.py` exists and holds its unit tests in `unittest` classes. Add one class `DottedCircle` to it with one test. The test builds the serif-like masters of the harness, calls `dotted_circle(fonts, 0.96)` and asserts dot widths of 61, 121 and 181 and a ring height of 1020, each within 1 unit. Import `build_sans` inside the test the way that file's `SiteHelpers` class imports `build_site`, and skip the test if the import fails. `tools/check.py` then joins the `Code:` commit of Step 5, and `~/repos/Katagami/.venv/bin/python -B tools/check.py` must still end with `OK`. If that plan has not landed, add no test file.
- The shipped result is verified by Steps 8 and 9 on the real files.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `$PY build/advisor-009/harness.py` prints `dot 61`, `dot 121`, `dot 181` and `ring height 1020` for the serif-like masters
- [ ] `rg -c "stem is measured as it stood before the serifs were cut" SPEC.md` prints `1`
- [ ] Step 8's measurement shows a ring height of 1020 at all three weights in both Serif files
- [ ] Step 9's comparison ends with `OK` for the roman and the Italic, or with the one `MVAR` and `OS/2` case that step allows
- [ ] Kevin's approval of the proof is recorded in your report, with his answer on when the fonts are committed
- [ ] `git diff --name-only <the commit this branch started from>..HEAD` lists only `tools/build_sans.py`, `SPEC.md`, `tools/check.py` if the Test plan added a test, and, if committed, the two files in `fonts/serif/`
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- The code at the locations in "Current state" does not match the excerpts.
- The harness in Step 2 does not print the six expected lines before the change. The harness or the environment is then wrong, and the fix cannot be judged.
- Step 9 reports any glyph other than `uni25CC`, any advance, any letter that shapes differently alone, any of Katagami's own marks, or a table outside the expected set. The likely cause is a build input that moved since 1.2, such as a Noto file fetched from `main` or a newer library in `.venv`. Do not commit the fonts. Report the script's full output.
- The rebuild fails, or its log does not end with the `finished` line. Report the last 40 lines of the log.
- Less than 30 GB is free on `/System/Volumes/Data` before Step 7.
- Kevin has not answered at Step 6 or Step 10. Wait. Do not rebuild or commit on your own.
- The fix appears to need a change to `stem()`, to `fontops.py` or to `build_world.py`.

## Maintenance notes

- `plans/015-windows-clipping-box-all-masters.md` also rewrites the Serif files. If both plans run, land that plan's code before Step 7 here. The rebuild then writes the new clipping box in the same pass, and Serif needs no second pass.
- The website still serves the 1.2 web fonts. After the fonts are committed, a full `tools/build_site.py` run recuts Serif's slices. It takes almost 3 hours and is a separate task, as are the version number and the release. Two font files that differ should not both carry version 1.200 in public for long, which is why Step 10 asks Kevin when to commit.
- If `scale_outlines` ever scales the values it finds in `f.lib`, remove the `* scale` in `dotted_circle`, or the dots become too small.
- Any new code that calls `stem()` after `cut_serifs` has the same hazard. It should read `SERIF_STEM_KEY` the way `small_caps` and `dotted_circle` do.
- Step 9 samples layout through HarfBuzz. It does not compare every GPOS value. A reviewer should look at the proof's Devanagari, Tibetan, Thai and Arabic columns for marks that sit oddly on the larger ring.
- Fontbakery checks that a dotted circle exists and that marks attach to it. It does not check its size, so it did not catch this.
