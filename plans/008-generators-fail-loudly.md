# Plan 008: The site generators and the build script stop with a message instead of writing to the wrong place or building nothing

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**, in the fonts worktree:
> `git diff --stat b648dbb..HEAD -- tools/build_site.py tools/build_seo.py tools/build_map.py tools/build_mono.py tools/build.sh tools/og.mjs tools/readme.mjs tools/stills.mjs`
> If any of these files changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P2
- **Effort**: M
- **Risk**: LOW
- **Depends on**: none
- **Category**: dx
- **Repository**: `Kevin-Liu-01/Katagami` at `~/repos/Katagami` (the fonts repository). Nothing is committed in the site repository. A site worktree is needed only to verify.
- **Planned at**: fonts commit `b648dbb`, site commit `fca0c77`, 2026-11-09

## Why this matters

The tools that write the website look for the site checkout in the folder beside the fonts repository. A git worktree of the fonts repository lives at `~/repos/Katagami/.claude/worktrees/<name>`, so the folder beside it is `.claude/worktrees/Katagami-Website`, which does not exist. The tools then treat the missing folder as an old static site and create it. A full `tools/build_site.py` run takes hours and writes about 125 MB there, and the real site never changes. `tools/build.sh` has the same kind of fault: a mistyped target fetches the sources, builds nothing and exits 0. `tools/build_mono.py` reads Katagami Sans's masters from `build/` without checking that they exist or are current. After this plan each of these cases stops at once with a message that says what to do.

## Current state

All paths are relative to the fonts repository root.

- `tools/build_site.py` writes web fonts, `data.js`, the download zip and the page records into the site. Lines 54 to 59:

```python
ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("KATAGAMI_SITE", ROOT.parent / "Katagami-Website"))
# a site checkout that is a Next app serves its files from public/ and renders
# its pages from the JSON records in content/
NEXT = (SITE / "next.config.ts").exists()
PUBLIC = SITE / "public" if NEXT else SITE
```

  Its `main()` (line 1136) starts with `(PUBLIC / "fonts").mkdir(parents=True, exist_ok=True)`, which is what creates the wrong tree. Its last lines pick the entry point: `write_pages() if "--pages" in sys.argv else write_data() if "--data" in sys.argv else first_fonts() if "--first" in sys.argv else main()`.
- The same file still carries the static site's output path. `emit()` (lines 965 to 975) and `write_site_facts()` (lines 978 to 982) branch on `NEXT`:

```python
def emit(here: str, page: str, meta: dict, facts: dict, stamps: dict) -> None:
    """Write one page: an HTML document beside the others for the static site, a
    record under content/pages/ for the Next app."""
    if NEXT:
        out = SITE / "content" / "pages" / (("index" if here == "/" else here.strip("/")) + ".json")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(record(page, meta, stamps), ensure_ascii=False, separators=(",", ":")))
        return
    out = SITE / (("index" if here == "/" else here.strip("/")) + ".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(wrap(page, here, meta, facts, stamps))
```

  Only the static branch uses `wrap()` (lines 937 to 947), `head_html()` (lines 867 to 909), `nav_html()` (lines 725 to 758), `footer_html()` (lines 761 to 805) and the constants `MARK`, `SPARKLES`, `SEARCH`, `TRAY`, `GITHUB` and `LINKS` (lines 101 to 108). The site has been a Next.js app since October, and its header and footer live in `components/SiteHeader.tsx` and `components/SiteFooter.tsx` in the site repository.
- `tools/build_seo.py` line 26 to 27 imports `PUBLIC`, `SITE`, `emit` and `wrap` from `build_site`. It calls `emit` once (line 805) and never calls `wrap`. Its `main()` is at line 883.
- `tools/build_map.py` lines 38 to 39 repeat the fallback, and `main()` (line 113) starts with `OUT.mkdir(parents=True, exist_ok=True)`:

```python
SITE = Path(os.environ.get("KATAGAMI_SITE", ROOT.parent / "Katagami-Website"))
OUT = (SITE / "public" if (SITE / "next.config.ts").exists() else SITE) / "map"
```

- `tools/og.mjs` and `tools/readme.mjs` lines 10 to 12, and `tools/stills.mjs` lines 20 to 21, do the same in JavaScript. Each then calls `fs.mkdirSync(..., { recursive: true })` on a folder under the site.

```js
const SITE = process.env.KATAGAMI_SITE || path.resolve(ROOT, "../Katagami-Website");
// a Next app serves the site's files from public/
const PUB = fs.existsSync(path.join(SITE, "next.config.ts")) ? path.join(SITE, "public") : SITE;
```

- `tools/build.sh` line 8 reads the target with `which="${1:-all}"`. Line 54 is `wants() { [[ "$which" == all || "$which" == "$1" || "$which" == "$1-$2" ]]; }`. Lines 79 to 81 run `tools/build_cjk.py` only for `cjk` or `all`. Nothing rejects any other word, so `tools/build.sh cjk-italic` or `tools/build.sh Sans` fetches the sources and exits 0. `tools/build_cjk.py` already accepts `--roman` and `--italic` (its line 260).
- `tools/build_mono.py` lines 61 to 64 name the masters it reads, and `main()` (line 565) deletes and recreates `build/mono` before it opens them. `interpolate_bold()` (lines 118 to 125) runs fontmake with `check=True, capture_output=True`, so a failure shows the command and none of fontmake's own output. `tools/build_sans.py` writes `build/sans/KatagamiSans.designspace` last, after the masters, and it imports `fontops`, `outline`, `missing` and `profiles` from `tools/kerf_build/`.

```python
SANS = ROOT / "build" / "sans"
OUT = ROOT / "build" / "mono"
SANS_ITALIC = ROOT / "build" / "sans-italic"
OUT_ITALIC = ROOT / "build" / "mono-italic"
```

Conventions to match: the Python tools use module docstrings, one-line function docstrings that say what the function yields, type hints and long lines. Comments are lowercase sentences that explain why. See `tools/build_map.py` lines 1 to 45 as the exemplar.

Design decision, already made: a tool that cannot find the site fails and asks for `KATAGAMI_SITE`. It does not search for `~/repos/Katagami-Website` through `git rev-parse --git-common-dir`, because writing into the main site checkout from a worktree is rarely what the person running it wants.

## Environment

- Work in a new git worktree of `~/repos/Katagami` on branch `advisor/008-generators-fail-loudly`. Never edit the main checkouts at `~/repos/Katagami` or `~/repos/Katagami-Website`. Never read or commit `.env.local`.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh` without `BUILD_DRY=1`, a full `tools/build_site.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours.
- Before creating the site worktree, run `df -h /System/Volumes/Data`. If less than 30 GB is free, tell the operator and wait.
- Do not push, deploy or open a pull request.

Set these once per shell:

```bash
export FONTS_WT="$(git rev-parse --show-toplevel)"        # run inside the fonts worktree
export PY="$HOME/repos/Katagami/.venv/bin/python"
export SITE_WT="$HOME/katagami-worktrees/008-site"        # any folder outside both main checkouts, not named Katagami-Website beside the fonts worktree
git -C "$HOME/repos/Katagami-Website" worktree add --detach "$SITE_WT" origin/main
```

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Parse a Python file | `"$PY" -B -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" tools/build_site.py` | exit 0, no output |
| Parse the shell script | `bash -n tools/build.sh` | exit 0, no output |
| Parse a Node tool | `node --check tools/og.mjs` | exit 0, no output |
| Rewrite the page records | `KATAGAMI_SITE="$SITE_WT" "$PY" -B tools/build_site.py --pages` | exit 0. The run time is not measured. Expect about a minute and STOP if it passes 10 |
| Date-only check | see below | prints `0` |
| Reset the site worktree | `git -C "$SITE_WT" checkout -- .` | exit 0 |

The date-only check proves that a `--pages` run changed nothing in the site except dates and the footer's commit:

```bash
git -C "$SITE_WT" diff -U0 -- content public | /usr/bin/grep -E '^[+-][^+-]' \
  | sed -E 's/^[+-]//; s/[0-9]{4}-[0-9]{2}-[0-9]{2}/DATE/g; s/"commit": "[0-9a-f]*"/"commit": "HASH"/' \
  | sort | uniq -u | wc -l
```

## Scope

**In scope** (the only files you should modify):
- `tools/kerf_build/sitepath.py` (create)
- `tools/site-path.mjs` (create)
- `tools/build_site.py`, `tools/build_seo.py`, `tools/build_map.py`
- `tools/og.mjs`, `tools/readme.mjs`, `tools/stills.mjs` (only the lines that set `SITE`, `PUB` and `OUT`)
- `tools/build.sh`, `tools/build_mono.py`

**Out of scope** (do NOT touch, even though they look related):
- `README.md` and `SPEC.md`. Plans 011 and 012 own them.
- The `KATAGAMI_PLAYWRIGHT`, `CHROME` and `BASE` defaults in the three Node tools, and `GT_WORLD` in `tools/build_map.py`. Plan 011 owns them.
- The download section and `fresh()` in `tools/build_site.py`. Plans 013 and 018 own them.
- Anything in the site repository. The site worktree is for verification and must end with no changes.

## Git workflow

- Branch: `advisor/008-generators-fail-loudly`
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. One commit per step group is fine. Messages start with `Code:` and say what is now true, for example `Code: the script merge compares the core's axis map with the merged font's at avar's precision`.
- Do NOT push or open a PR.

## Steps

### Step 1: Record the baseline

Run `KATAGAMI_SITE="$SITE_WT" "$PY" -B tools/build_site.py --pages`, then the date-only check.

**Verify**: the date-only check prints `0`, and `git -C "$SITE_WT" status --porcelain | /usr/bin/grep -v '^ M content/' | wc -l` prints `0`. Then run `git -C "$SITE_WT" checkout -- .`.

### Step 2: One place resolves the site, and it refuses a folder that is not the site

Create `tools/kerf_build/sitepath.py`:

```python
"""Where the website checkout is, for the tools that write into it."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# the Katagami-Website checkout: KATAGAMI_SITE, or the folder beside this repository
SITE = Path(os.environ.get("KATAGAMI_SITE", ROOT.parent / "Katagami-Website"))
PUBLIC = SITE / "public"


def require_site() -> Path:
    """Stop unless SITE is a Katagami-Website checkout, so a run from a git worktree or with a
    mistyped KATAGAMI_SITE never writes a new tree somewhere else."""
    missing = [name for name in ("next.config.ts", "content", "public") if not (SITE / name).exists()]
    if missing:
        sys.exit(f"{SITE} is not a Katagami-Website checkout. It has no {', '.join(missing)}. "
                 "Set KATAGAMI_SITE to the checkout this run should write into.")
    return SITE
```

In `tools/build_site.py`, add `from kerf_build.sitepath import PUBLIC, SITE, require_site  # noqa: E402` after the `from kerf_build.fontops import VERSION as _VERSION` line, and replace lines 55 to 59 (everything from `SITE = Path(` through `PUBLIC = SITE / "public" if NEXT else SITE`) with the single line `NEXT = True  # removed with the static branch in step 6`. Keep the `ROOT =` line. In the `if __name__ == "__main__":` block, add `require_site()` as the first statement. If `rg -n '\bos\.' tools/build_site.py` now prints nothing, delete `import os`.

In `tools/build_seo.py`, add `from kerf_build.sitepath import require_site  # noqa: E402` after the `from build_world import` line, and make `require_site()` the first statement of `main()`.

In `tools/build_map.py`, add `from kerf_build.sitepath import PUBLIC, require_site` after the `from fontTools.ttLib import TTFont` line, replace lines 38 and 39 with `OUT = PUBLIC / "map"`, and make `require_site()` the first statement of `main()`.

**Verify**, from the fonts worktree:
- `env -u KATAGAMI_SITE "$PY" -B tools/build_site.py --pages; echo "exit $?"` prints the message that names `KATAGAMI_SITE` and `exit 1`.
- `KATAGAMI_SITE=/nonexistent/site "$PY" -B tools/build_seo.py; echo "exit $?"` prints the message and `exit 1` within a few seconds.
- `env -u KATAGAMI_SITE GT_WORLD=/nonexistent "$PY" -B tools/build_map.py; echo "exit $?"` prints the message and `exit 1`.
- `test ! -e "$(dirname "$FONTS_WT")/Katagami-Website" && echo "nothing written"` prints `nothing written`.
- `KATAGAMI_SITE="$SITE_WT" "$PY" -B tools/build_site.py --pages` exits 0 and the date-only check prints `0`. Reset the site worktree.

### Step 3: The Node tools use the same rule

Create `tools/site-path.mjs`:

```js
// Where the website checkout is, for the tools that write into it: KATAGAMI_SITE, or the
// folder beside this repository. A folder that is not a Katagami-Website checkout stops the
// run, so a git worktree or a mistyped KATAGAMI_SITE never gets a new tree written into it.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const SITE = process.env.KATAGAMI_SITE || path.resolve(ROOT, "../Katagami-Website");
const missing = ["next.config.ts", "content", "public"].filter((name) => !fs.existsSync(path.join(SITE, name)));
if (missing.length) {
  console.error(`${SITE} is not a Katagami-Website checkout. It has no ${missing.join(", ")}. Set KATAGAMI_SITE to the checkout this run should write into.`);
  process.exit(1);
}
export const PUB = path.join(SITE, "public");
```

In `tools/og.mjs` and `tools/readme.mjs`, delete the `const SITE = ...` line, the comment under it and the `const PUB = ...` line, and add `import { SITE, PUB } from "./site-path.mjs";` after the other imports. If a file never uses `SITE` afterwards, import only `PUB`. In `tools/stills.mjs`, delete the `const SITE = ...` line, import `PUB` the same way and change `OUT` to `path.join(PUB, "stills")`. A static import runs before the rest of the file, so the check comes before any `mkdirSync`.

**Verify**:
- `for f in og readme stills site-path; do node --check "tools/$f.mjs" || echo "BAD $f"; done` prints nothing.
- `env -u KATAGAMI_SITE node tools/stills.mjs; echo "exit $?"` prints the message and `exit 1`. The same holds for `og.mjs` and `readme.mjs`.
- `KATAGAMI_SITE="$SITE_WT" node -e 'import("./tools/site-path.mjs").then((m) => console.log(m.PUB))'` prints `$SITE_WT/public` with the variable expanded.
- `test ! -e "$(dirname "$FONTS_WT")/Katagami-Website" && echo "nothing written"` prints `nothing written`.

### Step 4: `tools/build.sh` rejects a target it does not know

After line 8 (`which="${1:-all}"`), add:

```bash
# BUILD_DRY=1 checks the target's name and stops before anything is fetched or built
case "$which" in
  all|sans|round|text|serif|mono|cjk) ;;
  sans-roman|sans-italic|round-roman|round-italic|text-roman|text-italic|serif-roman|serif-italic|mono-roman|mono-italic|cjk-roman|cjk-italic) ;;
  *) echo "tools/build.sh does not build '$which'. Usage: tools/build.sh [sans|round|text|serif|mono|cjk|all], or a member with -roman or -italic." >&2; exit 2 ;;
esac
[[ -n "${BUILD_DRY:-}" ]] && exit 0
```

Replace lines 79 to 81 (the `if [[ "$which" == cjk || "$which" == all ]]` block) with:

```bash
case "$which" in
  all|cjk) $PY tools/build_cjk.py ;;
  cjk-roman) $PY tools/build_cjk.py --roman ;;
  cjk-italic) $PY tools/build_cjk.py --italic ;;
esac
```

Update the usage comment on lines 3 and 4 so it lists `cjk-roman` and `cjk-italic` and names `BUILD_DRY`.

**Verify**:
- `bash -n tools/build.sh` exits 0.
- `for t in nonsense Sans sans-italics cjk-bold; do tools/build.sh "$t" >/dev/null 2>&1; echo "$t -> $?"; done` prints `2` for all four. Never pass an empty string here: `${1:-all}` turns it into `all`, which starts a full build.
- `for t in all sans round text serif mono cjk sans-roman sans-italic round-roman round-italic text-roman text-italic serif-roman serif-italic mono-roman mono-italic cjk-roman cjk-italic; do BUILD_DRY=1 tools/build.sh "$t" || echo "REJECTED $t"; done` prints nothing.
- `test ! -e vendor && test ! -e build && echo "nothing fetched"` prints `nothing fetched`.

### Step 5: `tools/build_mono.py` checks the Sans masters and shows fontmake's output

Add `import os` to the imports if it is missing. Below the `FEATURES =` line (line 65), add:

```python
# what Katagami Sans's masters are made from; masters older than any of these are stale
SANS_SOURCES = [ROOT / "tools" / "build_sans.py", *(ROOT / "tools" / "kerf_build" / f"{name}.py" for name in ("fontops", "outline", "missing", "profiles"))]


def require_sans(italic: bool) -> None:
    """Stop unless Katagami Sans's masters are in build/ and newer than the code that makes them."""
    for space in [SANS / "KatagamiSans.designspace"] + ([SANS_ITALIC / "KatagamiSans-Italic.designspace"] if italic else []):
        target = "sans-italic" if space.parent == SANS_ITALIC else "sans-roman"
        if not space.exists():
            sys.exit(f"{space.relative_to(ROOT)} is missing. Katagami Mono is fitted from Katagami Sans's masters, so run tools/build.sh {target} first.")
        newer = [p.relative_to(ROOT).as_posix() for p in SANS_SOURCES if p.stat().st_mtime > space.stat().st_mtime]
        if newer and not os.environ.get("MONO_STALE_SANS"):
            sys.exit(f"{space.relative_to(ROOT)} is older than {', '.join(newer)}. Run tools/build.sh {target} first, "
                     "or set MONO_STALE_SANS=1 to fit Mono from the masters as they are.")
```

Make `require_sans(italic)` the first statement of `main()`, before `out.exists()`. The Italic needs the roman masters too, which is why the roman designspace is always checked.

In `interpolate_bold()`, replace the `subprocess.run(...)` call with one that keeps the output and prints it on failure:

```python
    done = subprocess.run(
        [sys.executable, "-m", "fontmake", "-m", str(src),
         "-i", f"Katagami Sans {'Bold Italic' if italic else 'Bold'}", "-o", "ufo", "--output-dir", str(out)],
        capture_output=True, text=True,
    )
    if done.returncode:
        sys.stderr.write(done.stdout + done.stderr)
        sys.exit(f"fontmake could not interpolate Katagami Sans Bold from {src.relative_to(ROOT)}.")
```

**Verify**, in the fonts worktree, which has no `build/`:
- `"$PY" -B tools/build_mono.py; echo "exit $?"` prints `build/sans/KatagamiSans.designspace is missing. ...` and `exit 1`, and `test ! -e build && echo "nothing written"` prints `nothing written`.
- `mkdir -p build/sans && touch -t 202001010000 build/sans/KatagamiSans.designspace && "$PY" -B tools/build_mono.py; echo "exit $?"` prints a message that starts `build/sans/KatagamiSans.designspace is older than tools/build_sans.py` and `exit 1`.
- `rm -rf build` to clean up. `build/` is gitignored and belongs to your worktree.

### Step 6: Remove the static site's output path

Do this last. In `tools/build_site.py`:
1. Delete the functions `nav_html`, `footer_html`, `head_html` and `wrap`, and the constants `MARK`, `SPARKLES`, `SEARCH`, `TRAY`, `GITHUB` and `LINKS`. Before deleting each name, run `rg -n '\b<name>\b' tools/` and confirm that every match is inside one of these four functions or is the definition itself.
2. In `emit()`, delete the `if NEXT:` line, unindent its body, delete the `return` and delete the three lines after it. Change the docstring to `"""Write one page as a record under content/pages/."""`. Keep the five parameters, because `tools/build_seo.py` passes all five.
3. In `write_site_facts()`, delete the `if NEXT:` line and unindent its body.
4. Delete the `NEXT = True` line.
5. In the module docstring, replace the line `index.html  page.html wrapped in a document, asset URLs stamped with hashes` with `content/pages/*.json  a record per hand-written page, asset URLs stamped with hashes` and add the line `content/site.json  the numbers the header and footer print, and each asset's hash` under it.

In `tools/build_seo.py`, remove `wrap` from the `from build_site import (...)` list.

**Verify**:
- `rg -n '\b(NEXT|nav_html|footer_html|head_html|wrap|MARK|SPARKLES|SEARCH|TRAY|GITHUB|LINKS)\b' tools/build_site.py tools/build_seo.py tools/build_map.py | /usr/bin/grep -vE 'flex-wrap|overflow-wrap|class="wrap ' ` prints nothing. The three filtered patterns are CSS in the library stylesheet and markup that `tools/build_seo.py` writes.
- `for f in build_site build_seo build_map build_mono kerf_build/sitepath; do "$PY" -B -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "tools/$f.py" || echo "BAD $f"; done` prints nothing.
- `"$PY" -B -c "import sys; sys.path.insert(0, 'tools'); import build_seo, build_map; print('imports ok')"` prints `imports ok`.
- `KATAGAMI_SITE="$SITE_WT" "$PY" -B tools/build_site.py --pages` exits 0 and the date-only check prints `0`.

### Step 7: Clean up

Run `git -C "$SITE_WT" checkout -- .` and `git -C "$HOME/repos/Katagami-Website" worktree remove "$SITE_WT"`.

**Verify**: `git -C "$HOME/repos/Katagami-Website" worktree list | wc -l` prints the same count as before step 1, and `git -C "$HOME/repos/Katagami-Website" status --porcelain` is unchanged from before step 1.

## Test plan

The fonts repository has no test suite. The verification commands above are the tests, and each one is a regression case for a fault this plan removes: no `KATAGAMI_SITE` from a worktree, a mistyped `KATAGAMI_SITE`, an unknown build target, and missing or stale Sans masters. If `tools/check.py` exists when you run this plan, run `"$PY" -B tools/check.py` as well and expect it to pass.

## Done criteria

ALL must hold:

- [ ] Every verification in steps 1 to 7 gave its expected result.
- [ ] `git status --porcelain` in the fonts worktree lists only the files in "In scope".
- [ ] `test ! -e "$(dirname "$FONTS_WT")/Katagami-Website"` succeeds.
- [ ] `rg -n 'next\.config\.ts' tools/` matches only `tools/kerf_build/sitepath.py` and `tools/site-path.mjs`.
- [ ] The site repository has no new commit and no leftover worktree.
- [ ] `plans/README.md` status row updated.

## STOP conditions

Stop and report back if:

- The code at the lines in "Current state" does not match the excerpts.
- The baseline in step 1 does not print `0`. The generator's output then differs from the committed site for a reason this plan does not know about.
- The date-only check prints anything but `0` after step 2 or step 6. The refactor changed output.
- `rg` in step 6 finds a use of one of the names outside the four functions.
- A verification fails twice after a reasonable fix attempt.
- Any command would write inside `~/repos/Katagami` or `~/repos/Katagami-Website` other than the `git worktree` commands given here.

## Maintenance notes

- Every new tool that writes into the site should import from `tools/kerf_build/sitepath.py` or `tools/site-path.mjs` and call the check before its first write.
- Importing `build_site` still works without a site checkout. Only the entry points call `require_site()`, so a test that imports a pure helper such as `unicode_range` needs no site.
- The stale check in `build_mono.py` compares modification times. A fresh clone sets every source file's time to the clone time, which is older than any later build, so it does not fire there. It does fire after an edit to `kerf_build/fontops.py` that only Mono needed. `MONO_STALE_SANS=1` is the way through, and a reviewer should decide whether a warning would serve better than a stop.
- `tools/build.sh cjk-roman` and `cjk-italic` are new targets. `README.md` does not list them yet, and plan 012 owns the README.
- Plan 011 adds a `fetch` target to `tools/build.sh`. It must add `fetch` to the allowlist from step 4.
- Reviewers should read the removed functions once to confirm that nothing the Next app renders came from them.
