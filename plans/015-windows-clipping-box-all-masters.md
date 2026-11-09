# Plan 015: The Windows clipping box covers every master of every member

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**: `git diff --stat b648dbb..HEAD -- tools/finish.py SPEC.md fonts/sans fonts/round fonts/text fonts/serif fonts/mono`
> If any of these changed since this plan was written, compare the
> "Current state" excerpts and numbers against the live files before
> proceeding. On a mismatch, treat it as a STOP condition.

## Status

- **Priority**: P3
- **Effort**: S for the code. `tools/finish.py` then rewrites ten font files, and Kevin approves before they are committed.
- **Risk**: MED. The outlines do not change, but a vertical metric in every member's files does.
- **Depends on**: none. `plans/006-one-command-checks.md` is useful if it has landed, because `tools/check.py` then confirms that the fonts still match the README and SPEC.
- **Category**: bug
- **Repository**: `Kevin-Liu-01/Katagami` (public), local checkout `~/repos/Katagami`
- **Planned at**: commit `b648dbb`, 2026-11-09

## Why this matters

Windows GDI clips a glyph at the font's `usWinAscent` and `usWinDescent`. `tools/finish.py` sets both from `head.yMax` and `head.yMin`, and those cover the default master only, which is Regular. A merged script grows at Black. In the shipped 1.2 files of every proportional member, 15 glyphs fall below the box at weight 900, by up to 732 units in Sans, and up to 11 rise above it. Mono Bold has 3 glyphs above its box. Fontbakery checks the default instance only, so every QA run recorded in SPEC missed this. After this plan the box covers the tallest and deepest glyph at every master, and it is the same at every weight.

## Current state

All paths are relative to the repository root.

- `tools/finish.py` runs last on a member's two files in `fonts/<member>/` and rewrites them in place. It needs only the two font files and the modules in `tools/kerf_build/`. It does not read `build/` or `vendor/`.
- `tools/build.sh` calls it as `$PY tools/finish.py "$key"` at the end of each member's build (`tools/build.sh:72-74`) and as `$PY tools/finish.py mono` for Mono.
- `tools/build_cjk.py` sets the CJK companions' metrics itself. `finish.py` does not handle them.

The function at fault, `tools/finish.py:173-180`:

```python
def clipping(font: TTFont, family: list[TTFont]) -> None:
    """The Windows clipping box covers the tallest and deepest glyph of the
    roman and the Italic together, and never less than the typo metrics, so
    both files of a member have the same vertical metrics. USE_TYPO_METRICS
    keeps it out of the line spacing."""
    os2 = font["OS/2"]
    os2.usWinAscent = max([f["head"].yMax for f in family] + [os2.sTypoAscender])
    os2.usWinDescent = max([-f["head"].yMin for f in family] + [-os2.sTypoDescender])
```

How `family` is made and used, `tools/finish.py:497-503` and `:525`:

```python
def finish(key: str, only: str | None = None) -> None:
    stem = STEMS[key]
    family = PROFILES[key].family if key in PROFILES else "Katagami Mono"
    roman_path = ROOT / "fonts" / key / f"{stem}[wght].ttf"
    italic_path = ROOT / "fonts" / key / f"{stem}-Italic[wght].ttf"
    roman = TTFont(roman_path) if roman_path.exists() else None
    family_fonts = [TTFont(p) for p in (roman_path, italic_path) if p.exists()]
    ...
        clipping(font, family_fonts)
```

`family_fonts` is used nowhere else. The values `clipping` reads are those of the two files as they stood on disk when `finish()` began.

`tools/build_world.py:478-481` also sets the box, per merged master, from that master's own `head.yMax` and `head.yMin`. `finish.py` overwrites the result afterwards, so that code needs no change. It has one lasting effect: the variable font gets an `MVAR` record with the tag `hcla`, which varies `usWinAscent` by weight. There is no `hcld` record for `usWinDescent`.

Measured in the committed 1.2 files with the script in Step 1. "Above" and "below" count glyphs outside the box in the `OS/2` table.

| Files | usWinAscent, usWinDescent | Highest and lowest point at the default | Highest and lowest point at the heaviest weight | Above, below at the heaviest | `MVAR` `hcla` at the heaviest |
|---|---|---|---|---|---|
| Sans, Round, and their Italics | 2985, 2076 | 2985, -2076 | 3210, -2808 | 11, 15 | +152 |
| Text, Serif, and their Italics | 2723, 1893 | 2723, -1893 | 2929, -2561 | 11, 15 | +139 |
| Mono | 2269, 691 | 2269, -691 | 2285, -691 | 3, 0 | none |
| Mono Italic | 2269, 691 | 2269, -691 | 2281, -691 | 1, 0 | none |

- No glyph is outside the box at the lightest weight or at the default in any of these ten files.
- The highest glyph at 900 is `uni0898` (U+0898, an Arabic sign). The lowest is `uni0F520FA80FA80F71`, a Tibetan stack with no code point of its own. In Mono the highest at 700 is `uni1E7A.ss07`.
- A renderer that applies `MVAR` raises the top of the box at 900 to 3137 in Sans and Round and to 2862 in Text and Serif. One glyph, `uni0898`, still rises above that, by 73 and 67 units. A renderer that does not apply `MVAR` clips all 11. Nothing in the file varies the bottom of the box, so all 15 glyphs below it are clipped either way.
- All ten files have USE_TYPO_METRICS set, and their `hhea` and typo metrics are 1984 and -494. A program that honours them does not use the box for line spacing.
- The eight CJK files are different by design. `tools/build_cjk.py:177-183` gives them Katagami's line as the box (969 and 241 on 1000 units per em) and turns USE_TYPO_METRICS off, and `SPEC.md:268` records that choice: "The hhea and win metrics hold Katagami's line". Their outlines pass that box at every weight, 34 glyphs above and 30 below at the default. That is a recorded decision, and this plan does not change it.

`SPEC.md:263` says: "The Windows clipping box grows to the tallest script." That holds at Regular only.

Two methods were compared for reading a file's extremes at each master. fontTools' glyph set at a location took about 90 seconds per weight for one 15,000-glyph file. HarfBuzz's glyph extents, through `uharfbuzz`, took 47 seconds for all 18 files at every weight and gave the same numbers. `uharfbuzz` is already in `requirements.txt`. No file in `tools/` imports it yet.

## Environment

- Work in a new git worktree on branch `advisor/015-windows-clipping-box-all-masters`. Never edit the main checkout at `~/repos/Katagami`.
- A fresh worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours, and this plan needs none of them. Step 5 runs `tools/finish.py`, and only after the go-ahead Step 4 asks for.
- Before Step 5, check that `df -h /System/Volumes/Data` shows at least 30 GB free, and tell the operator if it does not.
- Any site generator run from a fonts worktree needs `KATAGAMI_SITE=<absolute path of a Katagami-Website worktree>`. This plan runs none.
- Do not push, deploy or open a pull request.
- `build/` is gitignored. Keep every script and scratch file of this plan in `build/advisor-015/`.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Python | `~/repos/Katagami/.venv/bin/python -B` (called `$PY` below) | runs with fontTools and uharfbuzz |
| Syntax check | `$PY -c "import ast; ast.parse(open('tools/finish.py').read())"` | exit 0, no output |
| Measure | `$PY build/advisor-015/clip.py fonts/*/*.ttf` | 18 blocks, under a minute |
| Compare | `$PY build/advisor-015/tables.py OLD NEW` | ends with `OK` and exits 0 |
| Finish (Step 5 only) | `$PY tools/finish.py sans round text serif mono` | ten lines that end with `finished` |

## Scope

**In scope** (the only files you should modify):
- `tools/finish.py`: one import, one new function, `clipping`, two lines of `finish`, and item 5 of the module docstring
- `SPEC.md`: one sentence at line 263
- The ten files in `fonts/sans/`, `fonts/round/`, `fonts/text/`, `fonts/serif/` and `fonts/mono/`, rewritten by `tools/finish.py` and committed only after Kevin approves

**Out of scope** (do NOT touch, even though they look related):
- `tools/build_world.py:478-481`. `finish.py` overwrites what it sets.
- `tools/build_cjk.py` and the eight files in `fonts/cjk/`. Their box is a recorded decision.
- The `hhea` and typo metrics. They set the line and must stay 1984 and -494.
- `VERSION` in `tools/kerf_build/fontops.py`, the README, the website and the release. See Maintenance notes.

## Git workflow

- Branch: `advisor/015-windows-clipping-box-all-masters`
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. Messages start with `Code:`, `Docs:` or `Fonts:`, for example "Code: the script merge compares the core's axis map with the merged font's at avar's precision". Code, docs and font binaries go in three separate commits, as the 1.2 release did (`2b22a51`, `0fae3a0`, `b648dbb`).
- Stage by explicit path and read `git diff --cached --stat` before each commit.
- Do NOT push or open a PR unless the operator instructed it.

## Steps

### Step 1: Measure all 18 files

Save this as `build/advisor-015/clip.py`:

```python
"""clip.py FILE...: each file's Windows clipping box against its outlines at the ends and the default of the weight axis."""
import sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont

for path in sys.argv[1:]:
    tt = TTFont(path, lazy=True)
    order, os2 = tt.getGlyphOrder(), tt["OS/2"]
    axis = next(a for a in tt["fvar"].axes if a.axisTag == "wght")
    varies = [r.ValueTag for r in tt["MVAR"].table.ValueRecord if r.ValueTag in ("hcla", "hcld")] if "MVAR" in tt else []
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    print(f"{path}: usWinAscent {os2.usWinAscent}, usWinDescent {os2.usWinDescent}, "
          f"USE_TYPO_METRICS {bool(os2.fsSelection & 0x80)}, MVAR varies {varies}")
    for w in sorted({axis.minValue, axis.defaultValue, axis.maxValue}):
        font.set_variations({"wght": w})
        hi, lo, over, under = (-10**9, ""), (10**9, ""), 0, 0
        for gid, name in enumerate(order):
            e = font.get_glyph_extents(gid)
            if e is None or (e.width == 0 and e.height == 0):
                continue
            top, bottom = e.y_bearing, e.y_bearing + e.height
            if top > hi[0]:
                hi = (top, name)
            if bottom < lo[0]:
                lo = (bottom, name)
            over += top > os2.usWinAscent
            under += -bottom > os2.usWinDescent
        print(f"  wght {w:g}: highest {hi[0]} ({hi[1]}), lowest {lo[0]} ({lo[1]}), above the box {over}, below the box {under}")
```

Run `mkdir -p build/advisor-015 && $PY build/advisor-015/clip.py fonts/*/*.ttf > build/advisor-015/before.txt; cat build/advisor-015/before.txt`. In zsh, quote nothing here. The glob matches the 18 files.

**Verify**: the output has 18 blocks and agrees with the table in "Current state". For example the block for `fonts/sans/KatagamiSans[wght].ttf` reads:

```
fonts/sans/KatagamiSans[wght].ttf: usWinAscent 2985, usWinDescent 2076, USE_TYPO_METRICS True, MVAR varies ['hcla']
  wght 100: highest 2985 (uni0898), lowest -1859 (uni0FC6), above the box 0, below the box 0
  wght 400: highest 2985 (uni0898), lowest -2076 (uni0FC6), above the box 0, below the box 0
  wght 900: highest 3210 (uni0898), lowest -2808 (uni0F520FA80FA80F71), above the box 11, below the box 15
```

The CJK blocks show a box of 969 and 241 with glyphs outside it at both weights. That is expected. Keep `before.txt`.

### Step 2: Measure every master in `tools/finish.py`

Make four edits in `tools/finish.py`.

1. Add `import uharfbuzz as hb` on a new line directly after the line `from fontTools.ttLib.tables.TupleVariation import TupleVariation`.

2. Replace the whole `clipping` function with these two functions:

```python
def master_extremes(path: Path) -> tuple[int, int]:
    """The highest and the lowest outline point of any glyph of the file at the
    lightest weight, the default and the heaviest. head.yMax and head.yMin
    cover the default master alone, and a merged script reaches further at Black."""
    tt = TTFont(path, lazy=True)
    axis = next(a for a in tt["fvar"].axes if a.axisTag == "wght")
    count = tt["maxp"].numGlyphs
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    top = bottom = 0
    for w in sorted({axis.minValue, axis.defaultValue, axis.maxValue}):
        font.set_variations({"wght": w})
        for gid in range(count):
            e = font.get_glyph_extents(gid)
            if e is not None:
                top, bottom = max(top, e.y_bearing), min(bottom, e.y_bearing + e.height)
    return top, bottom


def clipping(font: TTFont, extremes: list[tuple[int, int]]) -> None:
    """The Windows clipping box covers the tallest and deepest glyph of the
    roman and the Italic together at every master (master_extremes), and never
    less than the typo metrics, so both files of a member have the same
    vertical metrics and no weight is clipped. The box is the same at every
    weight: the MVAR records that would vary it (hcla, hcld), which the script
    merge leaves behind, are dropped. USE_TYPO_METRICS keeps it out of the
    line spacing."""
    os2 = font["OS/2"]
    os2.usWinAscent = max([top for top, _ in extremes] + [os2.sTypoAscender])
    os2.usWinDescent = max([-bottom for _, bottom in extremes] + [-os2.sTypoDescender])
    if "MVAR" in font:
        mvar = font["MVAR"].table
        mvar.ValueRecord = [r for r in mvar.ValueRecord if r.ValueTag not in ("hcla", "hcld")]
        mvar.ValueRecordCount = len(mvar.ValueRecord)
```

3. In `finish`, replace the line `family_fonts = [TTFont(p) for p in (roman_path, italic_path) if p.exists()]` with `extremes = [master_extremes(p) for p in (roman_path, italic_path) if p.exists()]`, and replace `clipping(font, family_fonts)` with `clipping(font, extremes)`.

4. In the module docstring, item 5 ends with "and both files clip at the tallest and deepest glyph of the two." Change that ending to "and both files clip at the tallest and deepest glyph of the two at every master."

**Verify**:
- `$PY -c "import ast; ast.parse(open('tools/finish.py').read())"` exits 0.
- `rg -n "family_fonts|head\"\]\.yM" tools/finish.py` prints nothing.
- This read-only check writes no file and prints the values below within a minute:

```bash
$PY - <<'EOF'
import sys
sys.path.insert(0, "tools")
from pathlib import Path
import finish
for p in sorted(Path("fonts").glob("[!c]*/*.ttf")):
    print(p, finish.master_extremes(p))
EOF
```

Expected: `(3210, -2808)` for the four files in `fonts/sans/` and `fonts/round/`, `(2929, -2561)` for the four in `fonts/text/` and `fonts/serif/`, `(2281, -691)` for `KatagamiMono-Italic[wght].ttf` and `(2285, -691)` for `KatagamiMono[wght].ttf`.

### Step 3: Change the SPEC sentence and commit the code and docs

In `SPEC.md`, line 263 ends with the sentence "The Windows clipping box grows to the tallest script." Replace that sentence with:

> The Windows clipping box covers the tallest and deepest glyph at every master, and it is the same at every weight. Through version 1.2 it covered the Regular master alone, and at Black 15 glyphs of each proportional member fell below it.

Make two commits, each staged by explicit path:

- `tools/finish.py` with the message `Code: the Windows clipping box covers every master, and no MVAR record varies it`
- `SPEC.md` with the message `Docs: SPEC says the Windows clipping box covers every master`

**Verify**: `rg -c "covers the tallest and deepest glyph at every master" SPEC.md` prints `1`, `rg -c "grows to the tallest script" SPEC.md` prints nothing and exits 1, and `git status --short` prints nothing.

### Step 4: STOP and ask Kevin for the go-ahead

Send Kevin `build/advisor-015/before.txt` and this summary, then wait for his answer.

- Running `tools/finish.py sans round text serif mono` rewrites ten font files in this worktree. Nothing is committed until he approves the result in Step 8.
- The box grows from 2985 and 2076 to 3210 and 2808 in Sans and Round, from 2723 and 1893 to 2929 and 2561 in Text and Serif, and from 2269 to 2285 at the top in Mono.
- Line spacing does not change in a program that honours USE_TYPO_METRICS. A program that ignores it and spaces lines by the box gets a taller line, by 957 units in Sans.
- This plan also drops the `MVAR` record `hcla`, so the box no longer grows with weight. If Kevin wants to keep that record, delete the four lines that begin with `if "MVAR" in font:` from `clipping`, and its docstring sentence about MVAR, amend the `Code:` commit and tell him the top of the box will then be 3362 at Black in a renderer that applies `MVAR`.

Do not continue without his yes.

### Step 5: Run `tools/finish.py` on the five members

After the go-ahead, and after `df -h /System/Volumes/Data` shows at least 30 GB free:

```bash
nohup ~/repos/Katagami/.venv/bin/python -B tools/finish.py sans round text serif mono > build/advisor-015/finish.log 2>&1 &
echo $! > build/advisor-015/finish.pid
```

Nobody timed `finish.py` on these files. Expect several minutes per file. Start only one copy, and do not edit any file under `tools/` while it runs. If you must stop it, kill only the PID in `build/advisor-015/finish.pid` after reading `ps -o pid,command -p <pid>`, then run `git checkout -- fonts/` to restore the files.

**Verify**:
- `ps -p "$(cat build/advisor-015/finish.pid)"` lists no process.
- `rg -c "finished$" build/advisor-015/finish.log` prints `10`, and the log holds no Python traceback.
- `git status --short` lists exactly ten modified files, all under `fonts/sans/`, `fonts/round/`, `fonts/text/`, `fonts/serif/` and `fonts/mono/`.

### Step 6: Measure again

Run `$PY build/advisor-015/clip.py fonts/*/*.ttf > build/advisor-015/after.txt; cat build/advisor-015/after.txt`.

**Verify**:
- Every line of the ten member files ends with `above the box 0, below the box 0`.
- The boxes are 3210 and 2808 in the four Sans and Round files, 2929 and 2561 in the four Text and Serif files, and 2285 and 691 in both Mono files.
- Every member file reports `MVAR varies []` and `USE_TYPO_METRICS True`.
- The highest and lowest points of every file are the same as in `before.txt`. `diff <(rg "^  wght" build/advisor-015/before.txt | sed 's/, above.*//') <(rg "^  wght" build/advisor-015/after.txt | sed 's/, above.*//')` prints nothing.
- The eight CJK blocks are identical in both files.

### Step 7: Prove that nothing else changed

Save this as `build/advisor-015/tables.py`:

```python
"""tables.py OLD NEW [--outlines]: which tables of two font files differ, and how."""
import io
import sys
from fontTools.ttLib import TTFont

old, new = TTFont(sys.argv[1]), TTFont(sys.argv[2])
tags = sorted((set(old.keys()) | set(new.keys())) - {"GlyphOrder"})
raw = [t for t in tags if t not in old or t not in new or old.reader[t] != new.reader[t]]
print("tables whose bytes differ:", " ".join(raw) or "none")
if old.getGlyphOrder() != new.getGlyphOrder():
    sys.exit("the glyph order differs: STOP")

def xml(font, tag):
    buf = io.StringIO()
    font.saveXML(buf, tables=[tag])
    return buf.getvalue().splitlines()

ALLOWED = {"OS/2": ("usWinAscent", "usWinDescent"), "head": ("checkSumAdjustment", "modified")}
bad = False
for tag in raw:
    if tag in ("glyf", "gvar", "loca"):
        continue
    if tag == "MVAR":
        a, b = ({r.ValueTag: r.VarIdx for r in f["MVAR"].table.ValueRecord} for f in (old, new))
        gone = sorted(set(a) - set(b))
        same = {k: v for k, v in a.items() if k in b} == b
        print(f"MVAR: records removed {gone}, the others {'unchanged' if same else 'CHANGED'}")
        bad = bad or not same or bool(set(gone) - {"hcla", "hcld"})
        continue
    a, b = xml(old, tag), xml(new, tag)
    lines = [(x.strip(), y.strip()) for x, y in zip(a, b) if x != y]
    if len(a) != len(b):
        print(f"{tag}: {len(a)} lines of XML against {len(b)}")
        bad = True
    elif not lines:
        print(f"{tag}: the same content in other bytes")
    else:
        print(f"{tag}: {len(lines)} lines differ")
        for x, y in lines[:12]:
            print(f"    {x}  ->  {y}")
        if any(not x.startswith(tuple(f"<{name} " for name in ALLOWED.get(tag, ()))) for x, _ in lines):
            bad = True
if {"glyf", "gvar", "loca"} & set(raw):
    if "--outlines" not in sys.argv:
        print("glyf, gvar or loca differ in bytes: run again with --outlines (about 4 minutes)")
        bad = True
    else:
        go, gn, vo, vn = old["glyf"], new["glyf"], old["gvar"].variations, new["gvar"].variations
        changed = []
        for name in old.getGlyphOrder():
            a, b = go[name].getCoordinates(go), gn[name].getCoordinates(gn)
            if [list(x) for x in a] != [list(x) for x in b] or vo.get(name, []) != vn.get(name, []):
                changed.append(name)
        print(f"glyphs whose outline or variations differ: {len(changed)} {changed[:20]}")
        bad = bad or bool(changed)
print("UNEXPECTED DIFFERENCES" if bad else "OK: only the Windows clipping box, its MVAR record and the file's checksum and date differ")
sys.exit(1 if bad else 0)
```

For each of the ten files, write the committed version to `build/advisor-015/old/` and compare. For example:

```bash
mkdir -p build/advisor-015/old
git show "HEAD:fonts/sans/KatagamiSans[wght].ttf" > "build/advisor-015/old/KatagamiSans[wght].ttf"
$PY build/advisor-015/tables.py "build/advisor-015/old/KatagamiSans[wght].ttf" "fonts/sans/KatagamiSans[wght].ttf"; echo "exit $?"
```

If a run says that glyf, gvar or loca differ in bytes, run that pair once more with `--outlines` as a third argument. That pass decodes every glyph and takes about 4 minutes. Run one at a time.

**Verify**: all ten comparisons end with `OK: only the Windows clipping box, its MVAR record and the file's checksum and date differ` and `exit 0`. The best case names only `MVAR OS/2 head` as differing in bytes for a proportional file and `OS/2 head` for a Mono file. Other tables may be listed as "the same content in other bytes", and glyf or gvar may differ in bytes while `--outlines` reports 0 glyphs. Both are acceptable, because `finish.py` decodes and writes those tables again.

If `tools/check.py` exists (from `plans/006-one-command-checks.md`), also run `$PY tools/check.py`. It must still print `0 mismatches` and `OK`.

### Step 8: STOP for Kevin's approval, then commit the fonts

Send Kevin `before.txt`, `after.txt` and the ten comparison results. Ask him whether he approves, and whether the ten files should be committed now, while the version is still 1.200, or held for the next release. Do not commit a font file without his yes.

After his yes, stage the ten files by explicit path, read `git diff --cached --stat`, and commit with the message `Fonts: every member's Windows clipping box covers every master`. Then remove `build/advisor-015/`.

**Verify**: `git status --short` prints nothing, and `git log --oneline -3` shows the `Fonts:`, `Docs:` and `Code:` commits. If Kevin holds the fonts, skip the commit, keep the worktree and say so in the index.

## Test plan

- The repository has no test suite at `b648dbb`. The read-only check in Step 2 is the test of `master_extremes`: it must return the six pairs listed there for the committed files.
- If `plans/006-one-command-checks.md` has landed, `tools/check.py` holds `unittest` classes. Add one class `Clipping` to it with one test, which asserts that `finish.master_extremes` returns a top of at most `usWinAscent` and a bottom of at least `-usWinDescent` for each of the ten member files in `fonts/`. That test fails on the 1.2 files and passes once Step 8 has committed the new ones, so add it in the `Fonts:` commit series, not before. If that plan has not landed, add no test file.
- Steps 6 and 7 verify the shipped result on the real files.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `rg -n "family_fonts" tools/finish.py` prints nothing
- [ ] `rg -c "covers the tallest and deepest glyph at every master" SPEC.md` prints `1`
- [ ] `after.txt` shows `above the box 0, below the box 0` on every line of the ten member files
- [ ] All ten runs of `tables.py` exit 0
- [ ] `git diff --stat HEAD -- fonts/cjk` prints nothing at every point of the plan
- [ ] Kevin's approval is recorded in your report, with his answer on when the fonts are committed
- [ ] `git diff --name-only <the commit this branch started from>..HEAD` lists only `tools/finish.py`, `SPEC.md`, `tools/check.py` if the Test plan added a test, and, if committed, the ten font files
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- The code at the locations in "Current state" does not match the excerpts, or Step 1's output disagrees with the table.
- The read-only check in Step 2 prints other values than the six pairs listed.
- A run of `tables.py` ends with `UNEXPECTED DIFFERENCES` after the `--outlines` pass. `finish.py` then changed something besides the box when it ran on a finished file. Restore the files with `git checkout -- fonts/`, and report the script's output for that file.
- `finish.log` holds a traceback, or fewer than ten `finished` lines.
- `after.txt` shows a different highest or lowest point than `before.txt` for any file. An outline moved.
- Kevin has not answered at Step 4 or Step 8. Wait. Do not rewrite or commit font files on your own.
- The fix appears to need a change to `tools/build_world.py`, to `tools/build_cjk.py` or to the `hhea` or typo metrics.

## Maintenance notes

- `plans/009-serif-dotted-circle.md` rebuilds the two Serif files. If this plan's `Code:` commit lands before that rebuild, the rebuild writes the new box itself. If the Serif files are rebuilt after Step 8, run Steps 6 and 7 on them again.
- The website's web fonts are cut from these files and carry the same `OS/2` table. After the fonts are committed, a full `tools/build_site.py` run recuts them. It takes almost 3 hours and is a separate task, as are the version number and the release.
- The box now follows the tallest merged glyph at Black, an Arabic sign above and a Tibetan stack below. A program that ignores USE_TYPO_METRICS spaces lines by the box, so its lines grow. If that turns out to matter, the alternative is a smaller box that accepts clipping of those few glyphs. That is Kevin's decision, and Step 4 puts it to him.
- `master_extremes` samples the lightest weight, the default and the heaviest, which are the three masters every member is built from. If a member ever gains a master between them, sample it too.
- The CJK companions keep a box smaller than their outlines by a recorded decision. Step 1's numbers for them (34 glyphs above and 30 below at the default) are worth showing Kevin once, with no change proposed here.
- Fontbakery's `family/win_ascent_and_descent` reads the default instance only. It passed before this plan and passes after it, and it cannot catch a regression of this kind. The `Clipping` test in the Test plan can.
