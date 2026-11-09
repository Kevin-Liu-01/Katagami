# Plan 017: The long builds are timed, and the stages that repeat work are cut where the timing says they matter

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**: `git diff --stat b648dbb..HEAD -- tools/build.sh tools/build_sans.py tools/build_world.py tools/build_site.py tools/finish.py tools/kerf_build/fontops.py`
> If any of these changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. Plans
> 008 and 011 change `tools/build_site.py` and `tools/build.sh` on purpose. A
> change to one of the functions quoted below is a STOP condition.

## Status

- **Priority**: P3
- **Effort**: M, plus two long timing runs that only Kevin starts
- **Risk**: MED. A cache with a wrong key would put old outlines into a new build. Every step therefore proves that its output is unchanged.
- **Depends on**: `plans/011-pin-and-declare-build-inputs.md` (pinned inputs make two runs comparable) and `plans/006-one-command-checks.md` (`tools/check.py` confirms the fonts after a trial run)
- **Category**: perf
- **Repository**: `Kevin-Liu-01/Katagami` (public), local checkout `~/repos/Katagami`
- **Planned at**: commit `b648dbb`, 2026-11-09

## Why this matters

A full build of Katagami Serif takes over 3 hours, a proportional member takes 15 to 40 minutes, and `tools/build_site.py` takes almost 3 hours under load. Reading the code shows three places that repeat or serialise work, but nobody has timed a single stage, so nobody knows which of them matters. This plan measures first. It then changes only the stages that take at least a tenth of their run, and each change must leave every output byte for byte as it was.

## Current state

All paths are relative to the repository root. No tool prints timings today. `tools/build_site.py` imports `time` only to write a date.

The order of a member's build, `tools/build.sh:57-75`:

```bash
proportional() {
  local key=$1 stem=$2
  mkdir -p "fonts/$key"
  if wants "$key" roman; then
    $PY tools/build_sans.py "$key"
    .venv/bin/fontmake -m "build/$key/$stem.designspace" -o variable \
      --output-path "build/$key/$stem-core[wght].ttf" --flatten-components
    $PY tools/build_world.py "$key"
  fi
  if wants "$key" italic; then
    $PY tools/build_sans.py "$key" --italic
    .venv/bin/fontmake -m "build/$key-italic/$stem-Italic.designspace" -o variable \
      --output-path "build/$key-italic/$stem-Italic-core[wght].ttf" --flatten-components
    $PY tools/build_world.py "$key" --italic
  fi
  if wants "$key" roman || wants "$key" italic; then
    $PY tools/finish.py "$key"
  fi
}
```

`README.md:151` says most of a member's time is "in fontmake and the script merge". That sentence is the only timing claim in the repository.

**Suspect A. The Italic step transforms the roman a second time.** `tools/build_sans.py:2218-2224`:

```python
def build(p: Profile, italic: bool = False) -> Path:
    fonts, corners = transform(p, italic)
    if italic:
        # each glyph is the roman's design, slanted: Inter Italic's drawing
        # stays only where it matches the roman's
        roman, roman_corners = transform(p)
        distances = design_distances(fonts, roman)
```

`transform(p)` is the whole roman pipeline of `tools/build_sans.py:2158-2215`, serifs and small capitals included. The roman step of the same build ran it minutes earlier. `transform` writes nothing to disk. The only writes in `build_sans.py` are in `build` and `write_designspace`. After `transform` returns, `build` changes the masters further (lines 2236-2239: it drops `FACETS_KEY`, erases open corners and unseats marks), so the Italic needs the roman as `transform` returned it, not as it was saved. `design_distances` (`tools/kerf_build/fontops.py:450-461`) then removes overlaps with skia-pathops for every glyph of both fonts in three masters and takes an all-pairs distance (`fontops.py:385-437`).

**Suspect B. The script merge subsets every Noto font again for each of eight member builds, one script at a time.** `tools/build_world.py:285-299`:

```python
    cmap = TTFont(noto_file(script)).getBestCmap()
    unicodes = [u for lo, hi in SCRIPTS[script] for u in range(lo, hi + 1) if u in cmap and u not in have]
    statics = _statics(_subset(script, unicodes), factor, work, script, slant_by)
    out = {style: _save(static, work / f"{script}-{style}.ttf") for style, static in statics.items()}
    dotted = dict.fromkeys(MASTERS)
    if 0x25CC in cmap:
        # the same subset with Noto's dotted circle kept, read for its anchors only
        with_dc = _statics(_subset(script, unicodes + [0x25CC]), factor, work, f"{script}-dc", slant_by)
```

`_statics` (`build_world.py:260-282`) saves the subset to disk and opens it again once per master: `instantiateVariableFont(TTFont(_save(font, work / f"{stem}.ttf")), location)`. `build` calls `script_masters` for the 28 scripts in a plain loop (`build_world.py:601-606`). The subset depends on the Noto file and on `unicodes` only. The member enters later, through `factor` (its x-height) and `slant_by`. All four proportional members map the same 8,346 characters, so `unicodes` should be the same in all eight runs.

**Suspect C. `build_site.py` cuts 246 web font slices one after another.** `tools/build_site.py:458-478`:

```python
def fresh(src: Path, out: Path) -> bool:
    """True when `out` was written after `src`, so a rerun can keep it."""
    return out.exists() and out.stat().st_mtime > src.stat().st_mtime


def woff2_slice(src: Path, unicodes, out: Path) -> None:
    if fresh(src, out):
        return
    ...
    font = TTFont(src)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=unicodes)
    sub.subset(font)
    font.flavor = "woff2"
    font.save(out)
```

`web_fonts` (`build_site.py:485-531`) calls it in nested loops over members, scripts, roman and Italic, and appends to `faces` after each call with `stamped(name)`, which hashes the file just written. Each call parses a variable font of 7 to 9 MB again. `main` (`build_site.py:1136-1146`) then runs `write_faces`, `first_fonts`, `write_downloads`, `write_data` and `write_pages`.

Other stages may be the real cost and are not suspects yet: the two fontmake runs, `build_variable` at `build_world.py:626`, the three `merge_master` calls at line 607 and `tools/finish.py`. Step 1 times them all.

Conventions to match: `tools/serif_lab/prep.py` already pickles masters into `build/` for reuse, which is the precedent for Step 3. `build/` is gitignored. Constants are upper case with a comment that says what they mean, and docstrings are full sentences.

Kevin's rules that bind this plan: SPEC principle 5 says the fonts are "generated from Inter's pinned sources by deterministic scripts", so no step may change an output. Each Italic glyph is its roman slanted, the Serif of 2026-10-27 is approved, and any glyph change needs Kevin's approval on a proof. This plan must cause no glyph change at all.

## Environment

- Work in a new git worktree on branch `advisor/017-build-time`. Never edit the main checkout at `~/repos/Katagami`.
- A fresh worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery yourself. They take 15 minutes to over 3 hours. Kevin starts the long runs of Step 2. The shorter trial runs of Steps 3 to 5 need the go-ahead Step 2 asks for.
- Before any run, check that `df -h /System/Volumes/Data` shows at least 30 GB free, and tell the operator if it does not.
- Any site generator run from a fonts worktree needs `KATAGAMI_SITE=<absolute path of a Katagami-Website worktree>`. Use a scratch worktree of the site, never `~/repos/Katagami-Website` itself.
- Never stop, queue or pause work because of memory. Stop every process you start by its exact PID, after reading `ps -o pid,command -p <pid>`. Never use `pkill` or `killall`. A process pool's workers are children of the PID you started. List them with `pgrep -P <pid>` and stop only those PIDs.
- Never edit a file under `tools/` while a run that uses it is going.
- Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Python | `~/repos/Katagami/.venv/bin/python -B` (called `$PY` below) | runs with fontTools and ufoLib2 |
| Python syntax | `$PY -c "import ast,sys; [ast.parse(open(f).read()) for f in sys.argv[1:]]" tools/build_sans.py tools/build_world.py tools/build_site.py tools/finish.py tools/kerf_build/timing.py` | exit 0, no output |
| Shell syntax | `bash -n tools/build.sh` | exit 0, no output |
| Fonts check | `$PY tools/check.py` (exists once plan 006 has landed) | `0 mismatches` and `OK` |
| Read timings | `rg '^timing' <log>` | one line per stage |

## Scope

**In scope** (the only files you should modify):
- `tools/kerf_build/timing.py` (create)
- `tools/build.sh`, `tools/build_sans.py`, `tools/build_world.py`, `tools/build_site.py`, `tools/finish.py`

**Out of scope** (do NOT touch, even though they look related):
- What any stage computes. Every transform, constant and output stays as it is.
- The second subset that keeps Noto's dotted circle. `SPEC.md` records why it is separate.
- A cache of the instanced and emboldened Noto masters. It would put a save and a reload where none is today. See Maintenance notes.
- `fresh()` and its use of file times. See Maintenance notes.
- Building members in parallel in `tools/build.sh`, and anything inside fontmake.
- Every file in `fonts/`. Trial runs rewrite some of them in the worktree. Restore them with `git checkout -- fonts/` and never commit them.

## Git workflow

- Branch: `advisor/017-build-time`
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. Messages start with `Code:`, for example "Code: the script merge compares the core's axis map with the merged font's at avar's precision".
- One commit per step that changes code. Stage by explicit path.
- Do NOT push or open a PR unless the operator instructed it.

## Steps

### Step 1: Print how long each stage takes

Create `tools/kerf_build/timing.py`:

```python
"""Stage timings for the build tools. `with stage("name"):` times a stage, and
one table is printed when the process ends. A name used more than once is
summed. The helper changes nothing a build writes."""

from __future__ import annotations

import atexit
import time
from contextlib import contextmanager

_TOTALS: dict[str, list] = {}  # name -> [seconds, times entered]


@contextmanager
def stage(name: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        entry = _TOTALS.setdefault(name, [0.0, 0])
        entry[0] += time.perf_counter() - start
        entry[1] += 1


@atexit.register
def _report() -> None:
    for name, (seconds, count) in _TOTALS.items():
        print(f"timing  {seconds:9.1f} s  {count:4d}x  {name}", flush=True)
```

Import it in each tool as `from kerf_build.timing import stage` beside the tool's other `kerf_build` imports, and wrap these stages. Wrapping means indenting the existing statements under a `with stage("..."):` line. Change no statement.

- `tools/build_sans.py`, in `build`: `"build_sans: transform"` around `fonts, corners = transform(p, italic)`, `"build_sans: roman transform for the Italic"` around `roman, roman_corners = transform(p)`, `"build_sans: design distances"` around the `design_distances` line, and `"build_sans: save masters"` around the loop that saves the UFOs.
- `tools/build_world.py`, in `build`: `"build_world: instance the member's masters"` around the `kerf = {...}` statement, `"build_world: script masters"` around the loop over `scripts`, `"build_world: merge masters"` around the `merged = {...}` statement, and `"build_world: build the variable font"` around the `build_variable` line. In `script_masters`, split `_statics(_subset(script, unicodes), ...)` into `sub = _subset(script, unicodes)` under `"script_masters: subset"` and `statics = _statics(sub, ...)` under `"script_masters: instance, embolden and scale"`, and put the whole `if 0x25CC in cmap:` body under `"script_masters: dotted-circle pass"`. These three are parts of `"build_world: script masters"`.
- `tools/build_site.py`, in `main`: one stage per call, named `"build_site: web_fonts"`, `"build_site: write_faces"`, `"build_site: first_fonts"`, `"build_site: write_downloads"`, `"build_site: write_data"` and `"build_site: write_pages"`.
- `tools/finish.py`, in `finish`: `"finish: " + path.name` around the body of the loop over the two files.
- `tools/build.sh`: add this function after the `wants()` function, and put `run ` in front of every line that starts a Python tool or fontmake, such as `run $PY tools/build_sans.py "$key"` and `run .venv/bin/fontmake -m ...`.

```bash
# run CMD...: the command, then how long it took, for the timing table (rg '^timing' on the log)
run() { local t=$SECONDS; "$@"; echo "timing  $((SECONDS - t)) s  $*"; }
```

**Verify**:
- Both syntax commands from "Commands you will need" exit 0.
- `$PY -c "import sys, time; sys.path.insert(0, 'tools'); from kerf_build.timing import stage
with stage('a'): time.sleep(0.2)
with stage('a'): pass"` prints one line that matches `timing        0.2 s     2x  a`.
- `rg -c "with stage\(" tools/build_sans.py tools/build_world.py tools/build_site.py tools/finish.py` prints 4, 7, 6 and 1.
- `git diff -w --stat` shows only the six in-scope files. Read `git diff -w` and confirm that, apart from the split in `script_masters`, every changed line is an import, a `with stage` line or a `run ` prefix.
- If `tools/check.py` exists, `$PY tools/check.py` ends with `OK`.

Commit with the message `Code: the build prints how long each stage took`.

### Step 2: STOP and ask Kevin for the timing runs and one go-ahead

The executor must not start these runs. Ask Kevin to run them from this branch, in a worktree that has `.venv`, `vendor/` and `build/ufo`, and with a scratch worktree of the site whose `public/fonts/*.woff2` files he deletes first, so every slice is cut:

```bash
tools/build.sh text  > build/timing-text.log 2>&1     # a typical member
tools/build.sh serif > build/timing-serif.log 2>&1    # the slow member, over 3 hours
KATAGAMI_SITE=<scratch site worktree> .venv/bin/python tools/build_site.py > build/timing-site.log 2>&1
rg '^timing' build/timing-*.log
```

Ask for the `timing` lines, for the paths of the two worktrees, and for one go-ahead that covers the trial runs of Steps 3 to 5. Name them: `tools/build_sans.py sans` once and `tools/build_sans.py sans --italic` three times, `tools/build_world.py text` four times, and `build_site.web_fonts()` once. Give him their expected lengths from his own numbers.

When the lines arrive, save them as `build/advisor-017/baseline.txt`. In the scratch site worktree run `shasum -a 256 public/fonts/*.woff2 > <fonts worktree>/build/advisor-017/slices-before.txt` and `git status --short public/fonts`. Then compute three shares:

| Hot spot | Its stages | Divided by |
|---|---|---|
| A | `build_sans: roman transform for the Italic` | the sum of the `run` lines of that member's log |
| B | `build_world: script masters`, roman and Italic runs added | the sum of the `run` lines of that member's log |
| C | `build_site: web_fonts` | the sum of the six `build_site:` lines |

**Verify**: `build/advisor-017/baseline.txt` holds a line for every stage name of Step 1, and your report states the three shares for Text and for Serif as percentages. A hot spot whose share is under 10 percent in both members (or in the site run, for C) is skipped. Write "skipped, N percent" for it in your report and in the index row. If some other stage holds more than half of a run, say which. It is outside this plan.

### Step 3: Hot spot A, reuse the roman transform in the Italic step

Skip this step if A's share is under 10 percent.

In `tools/build_sans.py`, add a function `roman_transform(p)` that returns what `transform(p)` returns, and call it in `build` in place of the second `transform(p)`. In the roman run of `build`, directly after `fonts, corners = transform(p, italic)` and before any other statement touches `fonts`, save the pair for the Italic.

- The cache file is `build/cache/transform-<p.key>.pickle`, with its key in `build/cache/transform-<p.key>.key`. Write the pickle to a `.part` file and rename it, then write the key.
- The key is a SHA-256 over: the bytes of `tools/build_sans.py` and of every `tools/kerf_build/*.py` in name order, `repr(p)`, the relative path, size and `st_mtime_ns` of every file under `build/ufo` and under `vendor/inter/src/features` in path order, and the versions `ufoLib2.__version__` and `fontTools.version`.
- `roman_transform` loads the pickle when the key file matches and the environment variable `KATAGAMI_NO_CACHE` is not set. Otherwise it runs `transform(p)` as today. It prints one line either way: `roman transform: read from build/cache` or `roman transform: computed`.
- The cache is read only from `build/`, which only the build writes. Say so in the function's docstring, because unpickling runs code.

**Verify**, after the go-ahead, with `build/ufo` and `vendor/` present in the worktree:

```bash
mkdir -p build/advisor-017
KATAGAMI_NO_CACHE=1 $PY tools/build_sans.py sans --italic && cp -R build/sans-italic build/advisor-017/italic-1
KATAGAMI_NO_CACHE=1 $PY tools/build_sans.py sans --italic && cp -R build/sans-italic build/advisor-017/italic-2
diff -r build/advisor-017/italic-1 build/advisor-017/italic-2 && echo "baseline is deterministic"
$PY tools/build_sans.py sans
$PY tools/build_sans.py sans --italic | rg "roman transform"
diff -r build/advisor-017/italic-1 build/sans-italic && echo "the cached run writes the same masters"
```

Expected: `baseline is deterministic`, then `roman transform: read from build/cache`, then `the cached run writes the same masters`. Then change one file under `tools/kerf_build/` in a throwaway way (`echo "# x" >> tools/kerf_build/slant.py`), run the Italic once more and confirm it prints `roman transform: computed`, then restore the file with `git checkout -- tools/kerf_build/slant.py`.

Commit with the message `Code: the Italic step reads the roman's transform from the roman step`.

### Step 4: Hot spot B, cut each Noto subset once and build the scripts side by side

Skip this step if B's share is under 10 percent. If only one of its two parts matters by the `script_masters:` lines, do only that part.

Part 1, the subset cache. In `tools/build_world.py`, add `_subset_file(script, unicodes) -> Path`. It returns `build/noto-cache/<script>-<key>.ttf`, where the key is the first 16 hex digits of a SHA-256 over the Noto file's bytes, `repr(sorted(unicodes))`, `fontTools.version` and `inspect.getsource(_subset)`. When the file is missing it writes `_subset(script, unicodes)` to a `.part` file and renames it. Change `_statics` to take that path and open it with `TTFont(path)` once per master, where today it saves `font` into `work` and opens that. The bytes each master opens are the same as today, which is why this cache cannot change an output.

Part 2, the pool. In `build`, replace the loop over `scripts` with a `concurrent.futures.ProcessPoolExecutor` whose `max_workers` is `int(os.environ.get("KATAGAMI_JOBS", "4"))`, and collect the results with `pool.map(script_masters, scripts, repeat(factor), repeat(have), repeat(work), repeat(slant_by))`, which returns them in the order of `scripts`. Append to `parts` and `dotted` in that order, exactly as the loop does today. `script_masters` already writes files whose names start with the script, so workers do not collide. The module's work already sits under `if __name__ == "__main__":`, which the pool needs on macOS.

**Verify**, after the go-ahead, in the worktree where Kevin's run left `build/text/KatagamiText-core[wght].ttf`. First save this as `build/advisor-017/same.py`:

```python
"""same.py OLD NEW: whether two font files hold the same content."""
import io
import sys
from fontTools.ttLib import TTFont

if open(sys.argv[1], "rb").read() == open(sys.argv[2], "rb").read():
    print("identical bytes")
    sys.exit(0)
a, b = TTFont(sys.argv[1]), TTFont(sys.argv[2])

def xml(font, tag):
    buf = io.StringIO()
    font.saveXML(buf, tables=[tag])
    return buf.getvalue()

differ = []
for tag in sorted((set(a.keys()) | set(b.keys())) - {"GlyphOrder", "head", "glyf", "gvar", "loca"}):
    if tag not in a or tag not in b:
        differ.append(tag)
    elif a.reader[tag] != b.reader[tag] and xml(a, tag) != xml(b, tag):
        differ.append(tag)
if a.getGlyphOrder() != b.getGlyphOrder():
    differ.append("glyph order")
else:
    ga, gb = a["glyf"], b["glyf"]
    va, vb = (f["gvar"].variations if "gvar" in f else {} for f in (a, b))
    for name in a.getGlyphOrder():
        ca, cb = ga[name].getCoordinates(ga), gb[name].getCoordinates(gb)
        if [list(x) for x in ca] != [list(x) for x in cb] or va.get(name, []) != vb.get(name, []):
            differ.append(f"glyph {name}")
            break
print("the same content in other bytes" if not differ else "DIFFERENT: " + ", ".join(differ))
sys.exit(1 if differ else 0)
```

Then run the merge four times. Runs 1 and 2 use the code of Step 1, so make them before you edit `build_world.py`, or from a second worktree at the Step 1 commit.

```bash
T="fonts/text/KatagamiText[wght].ttf"
$PY tools/build_world.py text && cp "$T" build/advisor-017/world-1.ttf     # before the change
$PY tools/build_world.py text && cp "$T" build/advisor-017/world-2.ttf     # before the change, again
$PY tools/build_world.py text && cp "$T" build/advisor-017/world-3.ttf     # after the change, cache empty
$PY tools/build_world.py text && cp "$T" build/advisor-017/world-4.ttf     # after the change, cache full
for n in 2 3 4; do $PY build/advisor-017/same.py build/advisor-017/world-1.ttf build/advisor-017/world-$n.ttf; done
git checkout -- fonts/
```

Expected: three lines, each `identical bytes`. `the same content in other bytes` is acceptable for run 2 only if runs 3 and 4 say the same. `rg '^timing' ` on the logs of runs 1 and 4 must show a smaller `build_world: script masters` in run 4. `git status --short fonts/` prints nothing after the checkout.

Commit with the message `Code: the script merge cuts each Noto subset once and builds the scripts side by side`.

### Step 5: Hot spot C, cut the web font slices side by side

Skip this step if C's share is under 10 percent.

In `tools/build_site.py`, change `web_fonts` in three ways and nothing else.

1. Replace each `woff2_slice(src, unicodes, out)` call with `jobs.append((src, sorted(unicodes), out))`, where `jobs` is a list made at the top of the function.
2. Replace each `stamped(name)` inside a `faces.append([...])` with the plain `name`. The list `faces` keeps its order, which decides the order of the rules in `katagami.css`.
3. Before `return faces`, run the jobs in a `ProcessPoolExecutor` with `max_workers=int(os.environ.get("KATAGAMI_JOBS", "4"))`, calling `woff2_slice` for each job and raising the first error. Then set `face[1] = stamped(face[1])` for every face.

Each worker parses one variable font of 7 to 9 MB, so four workers hold a few gigabytes between them. That is acceptable. `KATAGAMI_JOBS` lets Kevin choose another number.

**Verify**, after the go-ahead, against the scratch site worktree of Step 2:

```bash
SITE=<scratch site worktree>
rm "$SITE"/public/fonts/*.woff2
KATAGAMI_SITE="$SITE" $PY -c "import sys; sys.path.insert(0, 'tools'); import build_site; print(len(build_site.web_fonts()), 'faces')"
(cd "$SITE" && shasum -a 256 public/fonts/*.woff2) > build/advisor-017/slices-after.txt
diff build/advisor-017/slices-before.txt build/advisor-017/slices-after.txt && echo "every slice is byte for byte the same"
```

Expected: a face count, then `every slice is byte for byte the same`. The `rm` is safe because the files are in a scratch worktree and are written again by the next line. Confirm the path before you run it. If `diff` lists files, run `same.py` from Step 4 on each listed pair, old slice from `git -C "$SITE" show HEAD:<path>`. All must print `the same content in other bytes`. Otherwise this is a STOP condition.

Commit with the message `Code: build_site cuts the web font slices side by side`.

### Step 6: Report, and ask Kevin for a second timing run if he wants one

Report which hot spots were changed and which were skipped, with the shares from Step 2 and the before and after `timing` lines from the trial runs. Offer the commands of Step 2 again so Kevin can time a full Text build and a full site build on the new code. Remove `build/advisor-017/`, `build/cache/` and `build/noto-cache/` from the worktree when he has what he needs.

**Verify**: `git status --short` prints nothing, and `git log --oneline` shows one `Code:` commit per step that was not skipped.

## Test plan

- Each of Steps 3, 4 and 5 carries its own proof that the output did not change, on real inputs. Those proofs are the tests of this plan.
- If `plans/006-one-command-checks.md` has landed, add one test class `Timing` to `tools/check.py` with one test: enter `stage("x")` twice and assert that `kerf_build.timing._TOTALS["x"][1]` is 2. Model it on that file's `Outline` class.
- Add no test that runs a build. A build is too slow for `tools/check.py`.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] Both syntax commands exit 0
- [ ] `rg -c "with stage\(" tools/build_sans.py tools/build_world.py tools/build_site.py tools/finish.py` prints a count for all four files
- [ ] `build/advisor-017/baseline.txt` existed and the report states the three shares
- [ ] For every hot spot that was changed, its "Expected" lines were printed: `the cached run writes the same masters` for A, three `identical bytes` lines for B, `every slice is byte for byte the same` for C
- [ ] `git diff --stat HEAD -- fonts/` prints nothing
- [ ] `git diff --name-only <the commit this branch started from>..HEAD` lists only the six in-scope files, and `tools/check.py` if the Test plan added a test
- [ ] `plans/README.md` status row updated, with each skipped hot spot named

## STOP conditions

Stop and report back (do not improvise) if:

- A function quoted in "Current state" does not match the live code.
- Kevin has not sent the timing lines or the go-ahead. Wait. Do not start a build to get the numbers yourself.
- The baseline is not deterministic: `diff -r` of the two uncached Italic runs in Step 3 prints differences, or runs 1 and 2 of Step 4 print `DIFFERENT`. Two runs of unchanged code then disagree, which contradicts SPEC principle 5 and makes every proof in this plan worthless. Report the differing files or tables and change nothing further.
- A proof fails: the cached Italic masters differ, a merged font prints `DIFFERENT`, or a slice's content differs. Revert that step's commit and report.
- `unicodes` differs between two members for the same script in Step 4, which shows as a second cache file for one script after a Sans and a Text merge. The cache still works. Report it, because the members were assumed to map the same characters.
- A trial run fails with an error that the unchanged code does not produce.
- Less than 30 GB is free on `/System/Volumes/Data` before a run.

## Maintenance notes

- **Cache keys.** Both caches are safe only while their keys cover every input. If `transform` ever reads a new file or an environment variable, add it to the key in Step 3. Deleting `build/cache/` and `build/noto-cache/` is always safe.
- **Deferred, a cache of the instanced Noto masters.** The larger saving in the script merge would be to keep each script's instanced and emboldened master across the eight member builds. That puts a save and a reload between emboldening and scaling, where today the font stays in memory, so it needs its own proof that no coordinate rounds differently. It is not part of this plan.
- **Deferred, `fresh()`.** It compares file times, and a git checkout sets every file's time to the checkout. A fresh clone can therefore keep a stale slice or recut a current one. A content key, as `first_fonts` already uses, would fix it. `plans/008-generators-fail-loudly.md` and this plan both touch `tools/build_site.py`, so whoever lands second rebases.
- **`tools/build.sh`.** `plans/011-pin-and-declare-build-inputs.md` rewrites the top of this file. The `run` function and its prefixes belong in the build section below it and do not conflict in substance.
- **Workers print in any order.** Lines such as `NotoSansVai Thin: 3 glyphs keep a counter open` now interleave across scripts. The fonts do not depend on that order.
- A reviewer should read each cache's key function first, then check that Step 4 appends to `parts` and `dotted` in script order and that Step 5 keeps the order of `faces`.
- If the timing shows that fontmake or `build_variable` holds most of a build, the next gain is there, and it needs a plan of its own.
