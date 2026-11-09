# Plan 006: Each repository has one command that says whether it is sound

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in the `plans/README.md` beside this file, unless a reviewer dispatched
> you and told you they maintain the index.
>
> This plan has two parts. Part A changes the fonts repository and Part B
> changes the site repository. Each part stands alone, has its own drift
> check and its own done criteria, and can be done without the other.
>
> **Drift check for Part A (run first, in the fonts worktree)**:
> `git diff --stat b648dbb..HEAD -- fonts README.md SPEC.md tools/kerf_build/fontops.py tools/kerf_build/outline.py tools/build_site.py`
> **Drift check for Part B (run first, in the site worktree)**:
> `git diff --stat fca0c77..HEAD -- package.json README.md tsconfig.json lib/content.ts scripts`
> If a listed file changed, compare the "Current state" excerpts against the
> live files before proceeding. On a mismatch, treat it as a STOP condition,
> except where a step below says what to do.

## Status

- **Priority**: P2
- **Effort**: S for each part
- **Risk**: LOW (both parts add read-only checks and change no behaviour)
- **Depends on**: none. Part B picks up the `test` script of plan 005 and the `check:stamps` script of plan 007 when they exist, and works without them.
- **Category**: tests
- **Repository**: Part A changes `Kevin-Liu-01/Katagami` (public), local checkout at `~/repos/Katagami`. Part B changes `Kevin-Liu-01/Katagami-Website` (private), local checkout at `~/repos/Katagami-Website`.
- **Planned at**: fonts commit `b648dbb` and site commit `fca0c77`, 2026-11-09

## Why this matters

Neither repository has a test, a lint step or continuous integration. A font build takes from 15 minutes to over 3 hours, so nobody rebuilds to find out whether a change broke something, and the site's only check is a full production build. A rebuild that drops characters, a README that disagrees with the fonts, or a page record without its Markdown twin is found by a reader. This plan gives each repository one command that takes seconds, reads only committed files and fails loudly. Plans that change shipped fonts or build code use these commands as their proof.

## Current state

### Fonts repository

- `fonts/` holds 18 committed variable fonts. `README.md` and `SPEC.md` state their glyph and character counts in prose and tables. Nothing compares the two. The numbers below were read from the files on 2026-11-09 with fontTools, and every one agrees with the documents today.

| Files | Glyphs | Characters | Weight axis (low, default, high) | Named instances |
|---|---|---|---|---|
| Sans and Round romans | 15,211 | 8,346 | 100, 400, 900 | 9 |
| Sans and Round Italics, Text and Serif romans and Italics | 15,212 | 8,346 | 100, 400, 900 | 9 |
| Mono roman and Italic | 4,123 | 3,378 | 100, 400, 700 | 7 |
| CJK SC roman, Italic | 8,865, 8,866 | 8,138 | 100, 100, 900 | 9 |
| CJK TC roman, Italic | 15,239, 15,240 | 14,524 | 100, 100, 900 | 9 |
| CJK JP roman, Italic | 9,107, 9,108 | 7,729 | 100, 100, 900 | 9 |
| CJK KR roman, Italic | 15,195, 15,196 | 12,792 | 100, 100, 900 | 9 |

- Every file has name ID 5 `Version 1.200` and `head.fontRevision` 1.2 after rounding to three places. The version is defined once:

```python
# tools/kerf_build/fontops.py:23
VERSION = (1, 200)  # major, minor: "Version 1.200"
```

- The sentences and table rows the check reads:

```markdown
<!-- README.md:36, one row per member on lines 36-40 -->
| **Katagami Sans** | Interfaces and display: ... | 100 to 900 | 15,211 and 15,212 | `fonts/sans/KatagamiSans[wght].ttf`, ... |
<!-- README.md:70 -->
... Each proportional member maps 8,346 characters.
<!-- README.md:72 -->
- **Companions:** Katagami CJK SC (8,138 characters), TC (14,524), JP (7,729) and KR (12,792), built from ...
<!-- SPEC.md:183-184 -->
| Glyphs | 15,211 in Sans and Round and 15,212 in Text and Serif, of which about 3,725 are drawn by Katagami | 15,212 each | 4,123 each, all fitted to the cell |
| Characters | 8,346 | 8,346 | 3,378 each |
```

- The pure helpers the check tests. Each takes plain lists or sets and returns a value, so a test needs no font.
  - `tools/kerf_build/outline.py:287-336`: `polygon_area`, `inside_out` and `sound`. `sound` decides whether a thinned or emboldened contour is kept, in every member.
  - `tools/build_site.py:445-455`: `unicode_range`, which writes the `unicode-range` of each face in the web stylesheet. `tools/build_site.py:1083-1097`: `cmap_runs`, which packs each member's characters for the site's glyph tables.
- Importing `tools/build_site.py` is safe without a site checkout. Its module level (lines 30 to 111, read on 2026-11-09) only reads `KATAGAMI_SITE`, tests whether `next.config.ts` exists and builds tables. It creates no folder and writes no file. It needs `pathops`, `ufoLib2` and fontTools, which `requirements.txt` installs.
- Conventions to match: every tool starts with a module docstring that shows how to run it, then `from __future__ import annotations`. Imports that follow a `sys.path.insert` carry `# noqa: E402`. Long lines are normal in `tools/`. There is no formatter and no linter.
- The README's "Repository" table (`README.md:163-184`) lists each tool in a row. The row for `tools/logo.py` is line 182.

### Site repository

- `package.json:6-10` has three scripts, `dev`, `build` and `start`. There is no `typecheck`, `test` or `check`.
- `pnpm exec tsc --noEmit --incremental false` exited 0 at `fca0c77`, also in a tree with no `next-env.d.ts`. `tsconfig.json:19` sets `incremental`, which would write `tsconfig.tsbuildinfo`, so the flag `--incremental false` keeps the command read-only.
- `lib/content.ts:46-61` turns every JSON file under `content/pages/` into a route. Each record carries a `path` and an `image`:

```ts
// lib/content.ts:7-12
export type PageRecord = {
  path: string;
  title: string;
  description: string;
  image: string;
```

- `proxy.ts:9-10` serves `public/<path>.md` to a request that asks for Markdown, and `public/index.md` for `/`. `public/sitemap.xml` lists `https://katagami.kevinliu.studio<path>` for each page. `app/[[...slug]]/page.tsx:26` builds the share image address from `/og/<image>.png`.
- At `fca0c77` the three sets agree: 315 records, 315 Markdown twins, 315 sitemap entries, and every record's share image exists. Nothing checks that. All of these files are written by `tools/build_site.py` and `tools/build_seo.py` in the fonts repository, and those tools never delete a file whose source is gone.
- Conventions to match: `package.json` has `"type": "module"`, so a script is an `.mjs` or `.js` ES module. Two-space indent, double quotes, semicolons. The README's "Files" table has one row per file and its "Working on it" list has six numbered steps (`README.md:143-148`).

### Environment rules for both repositories

- Work in a git worktree on branch `advisor/006-one-command-checks` in each repository you change. If your harness already placed you in a worktree, use it. Otherwise run `git -C ~/repos/Katagami worktree add -b advisor/006-one-command-checks ~/repos/Katagami/.claude/worktrees/advisor-006-checks origin/main` for Part A, and the same command with `~/repos/Katagami-Website` in both places for Part B.
- Never edit the main checkouts at `~/repos/Katagami` and `~/repos/Katagami-Website`. Never read or commit `.env.local`.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. Run Python as `~/repos/Katagami/.venv/bin/python -B`. The `-B` flag stops Python from writing `__pycache__` folders. That interpreter is Python 3.14 with fontTools 4.66.1.
- Never run `tools/build.sh`, any `tools/build_*.py`, `tools/finish.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours, and this plan needs none of them.
- A fresh site worktree has no `node_modules`. Before `pnpm install`, run `df -h /System/Volumes/Data`. If less than 30 GB is free, tell the operator and wait.
- `content/pages/`, `content/site.json` and most of `public/` are generated by the fonts repository's tools. Part B reads them and never edits them.
- Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Fonts check (Part A) | `~/repos/Katagami/.venv/bin/python -B tools/check.py` | `0 mismatches`, `Ran 7 tests`, `OK`, exit 0, about 20 seconds |
| Site install (Part B) | `pnpm install --frozen-lockfile` | exit 0 |
| Site typecheck | `pnpm typecheck` | exit 0, no errors |
| Site content check | `node scripts/check-content.mjs` | `315 records, 315 Markdown twins, 315 sitemap entries, 0 mismatches`, exit 0 |
| Site check | `pnpm check` | exit 0 |

## Scope

**In scope** (the only files you should modify):
- Part A: `tools/check.py` (create), `README.md` (one table row and one sentence)
- Part B: `scripts/check-content.mjs` (create), `package.json` (three scripts), `README.md` (one table row and one list step)

**Out of scope** (do NOT touch, even though they look related):
- `fonts/`. The check reads the fonts and never writes them.
- `tools/kerf_build/outline.py` and `tools/build_site.py`. The tests pin what these helpers do today. If a test fails, the test's expectation is wrong or the tree has drifted, and that is a STOP condition, not a reason to edit the helper.
- `SPEC.md`. If a number in it is wrong, report it.
- `content/`, `public/` and `tsconfig.json` in the site.
- A GitHub Actions workflow. See "Maintenance notes".
- pytest, ruff, eslint or any other new dependency.

## Git workflow

- Branch: `advisor/006-one-command-checks` in each repository.
- One commit per part. Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`.
- Fonts commit messages start with `Code:`, `Docs:` or `Fonts:`, for example "Code: the script merge compares the core's axis map with the merged font's at avar's precision". Use: `Code: tools/check.py checks the committed fonts against the README and SPEC and tests the pure helpers`
- Site commit messages are one declarative sentence that says what is now true, for example "Share previews play the hello film without the stray c". Use: `pnpm check checks the types and that every page record has its Markdown twin, sitemap entry and share image`
- Stage by explicit path. Read `git diff --cached --stat` before each commit.
- Do NOT push or open a pull request unless the operator instructed it.

## Steps

## Part A: the fonts repository

### Step A1: Create `tools/check.py`

Create the file with exactly this content. It was run against commit `b648dbb` when the plan was written and printed `18 files checked, 0 mismatches`, `Ran 7 tests` and `OK`.

```python
#!/usr/bin/env python3
"""Check that the committed fonts are what README.md and SPEC.md say they are.

    .venv/bin/python -B tools/check.py

It reads fonts/, README.md and SPEC.md, tests a few pure helpers of the build
code, and writes nothing. It builds nothing and takes about twenty seconds.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from kerf_build.fontops import VERSION  # noqa: E402
from kerf_build.outline import inside_out, polygon_area, sound  # noqa: E402

MEMBERS = ("sans", "round", "text", "serif", "mono")
WIDE, MONO, CJK = (100, 400, 900), (100, 400, 700), (100, 100, 900)  # the weight axis: lowest, default, highest
# file under fonts/ -> glyphs, characters, weight axis, named instances
EXPECT = {
    "sans/KatagamiSans[wght].ttf": (15211, 8346, WIDE, 9), "sans/KatagamiSans-Italic[wght].ttf": (15212, 8346, WIDE, 9),
    "round/KatagamiRound[wght].ttf": (15211, 8346, WIDE, 9), "round/KatagamiRound-Italic[wght].ttf": (15212, 8346, WIDE, 9),
    "text/KatagamiText[wght].ttf": (15212, 8346, WIDE, 9), "text/KatagamiText-Italic[wght].ttf": (15212, 8346, WIDE, 9),
    "serif/KatagamiSerif[wght].ttf": (15212, 8346, WIDE, 9), "serif/KatagamiSerif-Italic[wght].ttf": (15212, 8346, WIDE, 9),
    "mono/KatagamiMono[wght].ttf": (4123, 3378, MONO, 7), "mono/KatagamiMono-Italic[wght].ttf": (4123, 3378, MONO, 7),
    "cjk/KatagamiCJKSC[wght].ttf": (8865, 8138, CJK, 9), "cjk/KatagamiCJKSC-Italic[wght].ttf": (8866, 8138, CJK, 9),
    "cjk/KatagamiCJKTC[wght].ttf": (15239, 14524, CJK, 9), "cjk/KatagamiCJKTC-Italic[wght].ttf": (15240, 14524, CJK, 9),
    "cjk/KatagamiCJKJP[wght].ttf": (9107, 7729, CJK, 9), "cjk/KatagamiCJKJP-Italic[wght].ttf": (9108, 7729, CJK, 9),
    "cjk/KatagamiCJKKR[wght].ttf": (15195, 12792, CJK, 9), "cjk/KatagamiCJKKR-Italic[wght].ttf": (15196, 12792, CJK, 9),
}


def roman(key: str) -> str:
    return f"{key}/Katagami{key.title()}[wght].ttf"


def italic(key: str) -> str:
    return f"{key}/Katagami{key.title()}-Italic[wght].ttf"


def fonts() -> list[str]:
    """Every file in fonts/ against EXPECT and the version in kerf_build/fontops.py."""
    bad = []
    on_disk = {p.relative_to(ROOT / "fonts").as_posix() for p in (ROOT / "fonts").glob("*/*.ttf")}
    bad += [f"fonts/{name}: it is in fonts/ or in EXPECT, and not in both" for name in sorted(on_disk ^ set(EXPECT))]
    version = {"name 5": f"Version {VERSION[0]}.{VERSION[1]:03d}", "head.fontRevision": VERSION[0] + VERSION[1] / 1000}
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
    check("SPEC.md Coverage, Glyphs", r"\| Glyphs \| ([\d,]+) in Sans and Round and ([\d,]+) in Text and Serif[^|]*\| ([\d,]+) each \| ([\d,]+) each",
          spec, (EXPECT[roman("sans")][0], EXPECT[roman("text")][0], EXPECT[italic("sans")][0], EXPECT[roman("mono")][0]))
    check("SPEC.md Coverage, Characters", r"\| Characters \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) each \|",
          spec, (EXPECT[roman("sans")][1], EXPECT[italic("sans")][1], EXPECT[roman("mono")][1]))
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


class SiteHelpers(unittest.TestCase):
    """tools/build_site.py: the code point runs the web stylesheet and the glyph tables are written from."""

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


def main() -> int:
    bad = fonts() + documents()
    for line in bad:
        print("FAIL", line, flush=True)
    print(f"fonts and documents: {len(EXPECT)} files checked, {len(bad)} mismatches", flush=True)
    tests = unittest.main(module=__name__, argv=[sys.argv[0]], exit=False).result
    return 0 if not bad and tests.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
```

If the drift check listed any file under `fonts/`, the `EXPECT` table describes older fonts. Run the script anyway. Each `FAIL` line names one number. Change that number in `EXPECT` only when `README.md` and `SPEC.md` at HEAD state the same new number. If they do not, stop and report.

**Verify**: `~/repos/Katagami/.venv/bin/python -B tools/check.py; echo "exit $?"` → a line `fonts and documents: 18 files checked, 0 mismatches`, a line `Ran 7 tests`, a line `OK`, and `exit 0`
**Verify**: `git status --porcelain` → `?? tools/check.py` and nothing else (no `__pycache__`)

### Step A2: Add the check to the README

Text a reader sees follows the owner's copy rules: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, and no dashes. Table rows in this README are short phrases, and the new row follows them.

In `README.md`, add this row to the "Repository" table directly after the row for `tools/logo.py`:

```markdown
| `tools/check.py` | checks the fonts in `fonts/` against the numbers in this README and in SPEC.md, and tests the build's pure helpers |
```

In the "Building" section, add this paragraph directly after the paragraph that begins "The build fetches Inter's sources":

```markdown
`.venv/bin/python -B tools/check.py` checks the committed fonts against the numbers in this README and in SPEC.md. It builds nothing and takes about twenty seconds.
```

**Verify**: `grep -c 'tools/check.py' README.md` → `2`
**Verify**: `~/repos/Katagami/.venv/bin/python -B tools/check.py; echo "exit $?"` → still `0 mismatches` and `exit 0`

Commit: `git add tools/check.py README.md`, then the fonts message from "Git workflow".

### Step A3: Prove the check fails when a document is wrong

```bash
sed -i '' 's/Each proportional member maps 8,346 characters/Each proportional member maps 8,345 characters/' README.md
~/repos/Katagami/.venv/bin/python -B tools/check.py; echo "exit $?"
git checkout -- README.md
git status --porcelain
```

**Verify**: the second command prints `FAIL README.md, characters of a proportional member: the document says (8345,), the fonts have (8346,)`, then `1 mismatches`, then `exit 1`
**Verify**: the last command prints nothing, which shows the README is restored

## Part B: the site repository

### Step B1: Install and confirm the baseline

```bash
pnpm install --frozen-lockfile
pnpm exec tsc --noEmit --incremental false; echo "exit $?"
```

**Verify**: `exit 0` and no error lines

### Step B2: Create `scripts/check-content.mjs`

Create the file with exactly this content. It was run against commit `fca0c77` when the plan was written.

```js
// Every page record has its Markdown twin, its sitemap entry and its share
// image, and no twin or sitemap entry is left without a record.
//
//   node scripts/check-content.mjs      (from the repository root)
//
// It reads content/pages/, public/ and public/sitemap.xml and writes nothing.
import fs from "node:fs";
import path from "node:path";

const SITE_URL = "https://katagami.kevinliu.studio";
const root = process.cwd();
const pages = path.join(root, "content", "pages");
const pub = path.join(root, "public");
const bad = [];

const walk = (dir, ext, out = []) => {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(file, ext, out);
    else if (entry.name.endsWith(ext)) out.push(file);
  }
  return out;
};
const slashes = (file) => file.split(path.sep).join("/");

// a record at content/pages/compare/x.json is the page /compare/x, and index.json is /
const records = walk(pages, ".json").map((file) => {
  const rel = slashes(path.relative(pages, file)).replace(/\.json$/, "");
  return { file: slashes(path.relative(root, file)), route: rel === "index" ? "/" : `/${rel}`, page: JSON.parse(fs.readFileSync(file, "utf8")) };
});
const twinOf = (route) => (route === "/" ? "index.md" : `${route.slice(1)}.md`);
const twins = new Set(walk(pub, ".md").map((file) => slashes(path.relative(pub, file))));
const sitemap = fs.readFileSync(path.join(pub, "sitemap.xml"), "utf8");
const locs = new Set([...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]));
const locOf = (route) => SITE_URL + route;

for (const { file, route, page } of records) {
  if (page.path !== route) bad.push(`${file}: its path field is ${page.path}, and its place under content/pages makes it ${route}`);
  if (!twins.has(twinOf(route))) bad.push(`${file}: public/${twinOf(route)} is missing`);
  if (!locs.has(locOf(route))) bad.push(`${file}: sitemap.xml has no entry for ${locOf(route)}`);
  if (!fs.existsSync(path.join(pub, "og", `${page.image}.png`))) bad.push(`${file}: public/og/${page.image}.png is missing`);
}
const routes = new Set(records.map((r) => r.route));
for (const twin of twins) if (!routes.has(twin === "index.md" ? "/" : `/${twin.replace(/\.md$/, "")}`)) bad.push(`public/${twin}: no record in content/pages`);
for (const loc of locs) if (!routes.has(loc.slice(SITE_URL.length) || "/")) bad.push(`sitemap.xml: ${loc} has no record in content/pages`);

for (const line of bad) console.error("FAIL", line);
console.log(`${records.length} records, ${twins.size} Markdown twins, ${locs.size} sitemap entries, ${bad.length} mismatches`);
process.exit(bad.length ? 1 : 0);
```

**Verify**: `node scripts/check-content.mjs; echo "exit $?"` → `315 records, 315 Markdown twins, 315 sitemap entries, 0 mismatches` and `exit 0`

If the three counts are equal to each other but are not 315, pages were added or removed since this plan was written, and the check still passes. That is fine. If it prints mismatches, do not edit `content/` or `public/` to silence them. Report the `FAIL` lines.

### Step B3: Add the scripts to `package.json`

Add three scripts so the block reads as below. If plan 005 has already added a `test` script, or plan 007 a `check:stamps` or `prebuild` script, keep those lines.

```json
  "scripts": {
    "dev": "next dev -p 3078",
    "build": "next build",
    "start": "next start -p 3078",
    "typecheck": "tsc --noEmit --incremental false",
    "check:content": "node scripts/check-content.mjs",
    "check": "pnpm typecheck && pnpm run --if-present test && pnpm check:content && pnpm run --if-present check:stamps"
  },
```

`pnpm run --if-present NAME` runs the script when it exists and succeeds silently when it does not, so `check` works before and after plans 005 and 007.

**Verify**: `pnpm typecheck; echo "exit $?"` → `exit 0`
**Verify**: `pnpm check; echo "exit $?"` → the content line with `0 mismatches`, then `exit 0`
**Verify**: `git status --porcelain` → `package.json` modified and `scripts/` untracked, and no `tsconfig.tsbuildinfo`

### Step B4: Add the check to the README

The copy rules of Step A2 apply here too.

In the "Files" table of `README.md`, add this row directly after the row for `lib/content.ts`:

```markdown
| `scripts/check-content.mjs` | checks that every page record has its Markdown twin, its sitemap entry and its share image |
```

In the "Working on it" list, step 5 reads "Run `pnpm build` to check the production build." Replace that step with:

```markdown
5. Run `pnpm check`, which checks the types and the page records. Then run `pnpm build` to check the production build.
```

**Verify**: `grep -c 'pnpm check' README.md` → `1`
**Verify**: `grep -c 'scripts/check-content.mjs' README.md` → `1`

Commit: `git add scripts/check-content.mjs package.json README.md`, then the site message from "Git workflow".

### Step B5: Prove the check fails when a twin is missing

```bash
T="$(mktemp -d)"; mv public/about.md "$T/about.md"
node scripts/check-content.mjs; echo "exit $?"
mv "$T/about.md" public/about.md; rmdir "$T"
git status --porcelain
```

**Verify**: the second command prints `FAIL content/pages/about.json: public/about.md is missing`, then `1 mismatches`, then `exit 1`
**Verify**: the last command prints nothing

## Test plan

- Part A's new tests live inside `tools/check.py`, in two `unittest` classes with seven tests. `Outline` covers the signed area of a square both ways round, the area of a lobe wound against its contour (400 units in the example), and `sound` on a contour that shrank inside itself, turned round, shrank below a fifth, left its old outline, fell under the floor or grew a lobe. `SiteHelpers` covers `unicode_range` joining runs, refusing a gap of 256 or more and never claiming a code point of another face, and `cmap_runs` packing four characters and unpacking to the same four.
- Part A's font and document checks are not unit tests. They compare 18 files and 9 document statements with one table.
- Part B writes no unit test. `scripts/check-content.mjs` is itself the check, and Step B5 proves it fails.
- No existing test serves as a pattern, because neither repository has one. These files are the pattern for later ones.
- Verification: the commands in "Commands you will need", and the two negative steps A3 and B5.

## Done criteria

Machine-checkable. ALL must hold for the part you did.

Part A:
- [ ] `~/repos/Katagami/.venv/bin/python -B tools/check.py` exits 0 and prints `0 mismatches`, `Ran 7 tests` and `OK`
- [ ] Step A3 printed `exit 1` with the README changed and the README is restored
- [ ] `git show --stat HEAD` lists `tools/check.py` and `README.md` and no other file
- [ ] `git status --porcelain` prints nothing, and `find tools -name __pycache__` prints nothing

Part B:
- [ ] `pnpm check` exits 0
- [ ] `pnpm typecheck` exits 0
- [ ] Step B5 printed `exit 1` with the twin moved away and the twin is restored
- [ ] `git show --stat HEAD` lists `scripts/check-content.mjs`, `package.json` and `README.md` and no other file
- [ ] `git status --porcelain` prints nothing

Both:
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- An excerpt in "Current state" does not match the live file.
- `tools/check.py`, exactly as given, reports a mismatch at `b648dbb` or a failing unit test. Report the lines. Do not change `EXPECT` or a test's expected value to make it pass, except under the rule in Step A1.
- The output says tests were skipped (`OK (skipped=3)`). That means `tools/build_site.py` no longer imports without the site checkout. Report the message it printed.
- The script wants a package that the venv at `~/repos/Katagami/.venv` does not have.
- `pnpm exec tsc --noEmit --incremental false` fails in Step B1 before you changed anything.
- `scripts/check-content.mjs`, exactly as given, reports mismatches at `fca0c77`.
- A step would need a file outside the in-scope list.

## Maintenance notes

- A release changes the fonts on purpose. The release then updates `EXPECT` in `tools/check.py`, `README.md` and `SPEC.md` in the same commit series, and the check proves the three agree. A plan that rebuilds a member should run `tools/check.py` before and after.
- `SiteHelpers` imports `tools/build_site.py`. If a later change makes that module refuse to import without the site checkout, the three tests are skipped and the output says so. A check for the site checkout belongs inside the functions that write, not at import time, so these tests keep running everywhere.
- The site's `check` grows by itself. Plan 005 adds `test`, and plan 007 adds `check:stamps`. `pnpm audit --prod` is deliberately not part of `check`, because it needs the network and its result changes without any commit.
- Deferred, not part of this plan: a GitHub Actions workflow per repository. For the fonts repository, one job on `ubuntu-latest` that checks out the repository, sets up Python 3.12, runs `pip install -r requirements.txt` and then `python -B tools/check.py`. For the site, one job that sets up Node 24 and pnpm 10.20.0, runs `pnpm install --frozen-lockfile` and then `pnpm check`. Both run in a few minutes and build no font. Neither repository has a `.github` folder today, and adding one is the owner's decision.
- A reviewer should confirm that both checks write nothing (`git status` stays clean after a run) and that each negative step really printed `exit 1`.
