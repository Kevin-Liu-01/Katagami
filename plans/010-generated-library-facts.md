# Plan 010: The generated library pages state only facts that are read from the fonts, the data and the record

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**
> Part A, in the fonts worktree: `git diff --stat b648dbb..HEAD -- tools/build_seo.py tools/build_site.py tools/build_mono.py tools/seo/typefaces.json`
> Part B, in the site worktree: `git diff --stat fca0c77..HEAD -- content public/sitemap.xml public/llms.txt`
> If any in-scope file changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P2
- **Effort**: M
- **Risk**: LOW
- **Depends on**: none. If plan 008 has landed, `emit()` no longer has an `if NEXT:` line, and step 4 applies to the body that remains.
- **Category**: bug
- **Repository**: Part A changes `Kevin-Liu-01/Katagami` at `~/repos/Katagami` (the generators). Part B commits their regenerated output in `Kevin-Liu-01/Katagami-Website` at `~/repos/Katagami-Website`.
- **Planned at**: fonts commit `b648dbb`, site commit `fca0c77`, 2026-11-09

## Why this matters

`tools/build_seo.py` writes the site's library pages, and several sentences on them are wrong today. Eighteen comparison pages say "The sources were checked on" the day the generator last ran, although nothing checks the sources. One page gives curve exponents of 2.13, 2.43 and 2.62 where the About page computes 2.12, 2.48 and 2.65 from the same fonts. One page says no member has rounder arcs than Katagami Text, and Katagami Serif does. Two pages list five of Katagami Mono's nine code ligatures, and `llms.txt` says every member has weights 100 to 900 although Mono stops at 700. Every one of the 315 sitemap dates and page dates also resets on each run, so the dates carry no information. After this plan each of these statements is read from its source, or it is not printed.

## Current state

Paths in Part A are relative to the fonts repository root.

- `tools/build_seo.py` line 34 is `TODAY = time.strftime("%Y-%m-%d")`. The `sources` block prints it (lines 186 to 189), and the sitemap prints it for every address (line 816):

```python
        elif kind == "sources":
            h.append('<div class="lib-sources"><b>Sources</b><ul>' + "".join(f'<li><a href="{u}" rel="nofollow noopener">{html.escape(u)}</a></li>' for u in b[1])
                     + f"</ul><p>The sources were checked on {TODAY}.</p></div>")
            m.append("**Sources**\n\n" + "\n".join(f"- {u}" for u in b[1]) + f"\n\nThe sources were checked on {TODAY}.")
```

```python
        sitemap.append(f"  <url><loc>{SITE_URL}{path}</loc><lastmod>{TODAY}</lastmod><priority>{prio}</priority></url>")
```

  Only `compare_pages()` makes a `sources` block (line 408): `("sources", [SITE_URL + (...), *other.get("sources", [])])`, where `other` is one entry of `tools/seo/typefaces.json`.
- `tools/seo/typefaces.json` is a list of 18 entries. Each has the keys `axes`, `designers`, `features`, `foundry`, `free_commercial`, `italics`, `license`, `name`, `scripts`, `sources`, `url`, `weights` and `year`. No entry records when it was checked. The file was added and last changed on 2026-10-15 (commits `2b67b1b` and `ff1ce4e`).
- `tools/build_seo.py` types curve numbers by hand. Line 221 (Sans): `"Quarter arcs reach 0.73 of the way to their corners. The arcs of a circle reach 0.552."` Line 227 (Round): `"Quarter arcs reach 0.69 of the way to their corners."` Line 237 (Text): `"Quarter arcs reach 0.59 of the way to their corners. No other member has rounder arcs."` Line 333 (the Katagami vs Inter page): `"Katagami Sans's quarter arcs reach 0.73 of the way to their corners, and the arcs of a circle reach 0.552. The other Katagami members are rounder than Katagami Sans."` Lines 517 and 518 (the squared curves page):

```python
          ("table", ["Curve", "Handle fraction f", "Superellipse exponent n"], [["Circle", "0.552", "2.00"], ["Katagami Text", "0.59", "2.13"], ["Katagami Round", "0.69", "2.43"], ["Katagami Sans", "0.73", "2.62"]]),
          ("p", "A larger f reaches further toward the corner and reads as squarer. The exponent n of the superellipse with the same reach is `n = -1 / log2(0.375 f + 0.5)`."),
```

- The measured numbers are in the site's `public/data.js`, which `tools/build_site.py` writes as `window.KERF = {...};`. Its `curves` object has `circle` with `f` 0.5523 and `n` 2.001, and one entry per member whose `outer` object holds `f` and `n`: text 0.5917 and 2.123, serif 0.5808 and 2.088, round 0.6881 and 2.481, sans 0.7262 and 2.654, mono 0.7261 and 2.653. `n` is a least-squares fit (`superellipse_n`, `tools/build_site.py` lines 353 to 363), not the closed formula on line 518, which gives 2.70 for an f of 0.73. The About page prints these values through `public/render.js`.
- `tools/build_seo.py` line 251 (the Mono page) says `"Code ligatures for ->, =>, !=, == and >= are off until you turn on dlig, and every character keeps its own cell."` Line 575 (the fonts in coding agents page) says `` "Its cell is 1,280 units wide, which is 0.625 em. Code ligatures for `->`, `=>`, `!=`, `==` and `>=` stay off until you turn on `dlig`, and each character in a ligature keeps its own cell." `` `tools/build_mono.py` lines 104 to 114 define nine in `LIGATURES`, a plain literal of glyph-name tuples: `===`, `!==`, `->`, `<-`, `=>`, `!=`, `==`, `>=` and `<=`.
- `tools/build_site.py` line 812 is the home page's description, which `llms.txt`, `index.md` and every page's structured data repeat: `f"Katagami is a free, open-source type family with five members: Sans, Round, Text, Serif and Mono. Each member is a variable roman and Italic with weights from 100 to 900, and the family sets {SCRIPT_COUNT} scripts plus Chinese, Japanese and Korean."` Line 80 already holds the ranges: `WEIGHTS = {"sans": "100 900", "round": "100 900", "text": "100 900", "serif": "100 900", "mono": "100 700"}`.
- `tools/build_site.py` line 703 sets `"date": time.strftime("%Y-%m-%d")` in `site_facts()`. Line 859 (`base_graph`, the family node every page carries) and line 917 (`page_graph`, the page's own node, whose `@id` ends in `#page`) both write `"dateModified": facts["date"]`. The footer prints the same value as "Built". `emit()` (lines 965 to 975) writes each record:

```python
    if NEXT:
        out = SITE / "content" / "pages" / (("index" if here == "/" else here.strip("/")) + ".json")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(record(page, meta, stamps), ensure_ascii=False, separators=(",", ":")))
        return
```

  A record has the keys `path`, `title`, `description`, `image`, `schema`, `ogType`, `graph`, `head`, `main` and `tail`. Asset addresses inside `head`, `main` and `tail` end in `?v=` and ten hex digits.
- `tools/build_seo.py` line 840 writes `build/og.json` in the fonts repository and never creates `build/`, so the tool fails at its last step in a fresh worktree.

Conventions to match: helpers have one-line docstrings that say what they return, and comments are lowercase sentences that explain why. `and_list()` and `members_phrase()` in `tools/build_seo.py` (lines 116 to 124) join names the way a sentence lists them. Use them. Lines 221, 227, 237 and 251 are in `member_pages()`, line 333 is in `compare_specs()`, lines 517 and 518 are in `guide_pages()`, and line 575 is in `agent_pages()`.

Kevin's copy rules apply to every sentence a reader sees: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, and no dashes. No other typeface is named outside /about and the library pages. Use the replacement sentences below word for word.

## Environment

- Work in a new git worktree of `~/repos/Katagami` and a new git worktree of `~/repos/Katagami-Website`, both on branch `advisor/010-generated-library-facts`. Never edit the main checkouts. Never read or commit `.env.local`.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours. This plan runs only `tools/build_site.py --pages` and `tools/build_seo.py`.
- Every generator run needs `KATAGAMI_SITE` set to the absolute path of the site worktree. Without it the tool writes into a new folder beside the fonts worktree.
- `content/pages/`, `content/site.json` and most of `public/` in the site are generated. Never edit them by hand.
- Before creating the site worktree, run `df -h /System/Volumes/Data`. If less than 30 GB is free, tell the operator and wait.
- Do not push, deploy or open a pull request.

```bash
export FONTS_WT="$(git rev-parse --show-toplevel)"        # run inside the fonts worktree
export PY="$HOME/repos/Katagami/.venv/bin/python"
export SITE_WT="$HOME/katagami-worktrees/010-site"        # any folder outside both main checkouts
git -C "$HOME/repos/Katagami-Website" worktree add -b advisor/010-generated-library-facts "$SITE_WT" origin/main
export KATAGAMI_SITE="$SITE_WT"
mkdir -p "$FONTS_WT/build"                                # gitignored. build_seo.py writes build/og.json
```

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Parse a Python file | `"$PY" -B -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" tools/build_seo.py` | exit 0, no output |
| Rewrite the eight hand-written page records | `"$PY" -B tools/build_site.py --pages` | exit 0 |
| Rewrite the library, twins, `llms.txt` and sitemap | `"$PY" -B tools/build_seo.py` | exit 0 and a line such as `307 library pages, 315 URLs in the sitemap, ...`. The run time is not measured. Expect minutes and STOP if it passes 20 |
| Date-only check | see below | prints `0` |

The date-only check proves that a run changed nothing in the site except dates and the footer's commit:

```bash
git -C "$SITE_WT" diff -U0 -- content public | /usr/bin/grep -E '^[+-][^+-]' \
  | sed -E 's/^[+-]//; s/[0-9]{4}-[0-9]{2}-[0-9]{2}/DATE/g; s/"commit": "[0-9a-f]*"/"commit": "HASH"/' \
  | sort | uniq -u | wc -l
```

## Scope

**In scope** (the only files you should modify):
- Part A: `tools/build_seo.py`, `tools/build_site.py`, `tools/seo/typefaces.json` (only to add `checked`, and only with Kevin's dates)
- Part B: whatever the two generator commands rewrite under `content/` and `public/` in the site worktree. You run the commands. You do not edit these files.

**Out of scope** (do NOT touch, even though they look related):
- `README.md` line 88, which also lists five ligatures. Plan 012 owns the README.
- The typed `"100 to 900"` cells on lines 452, 466 and 467 of `tools/build_seo.py`. They are correct today.
- The facts about other typefaces in `tools/seo/typefaces.json`. Do not change any value there except to add `checked`.
- `site_facts()["date"]` and the footer's "Built" line. A build date is what they claim to be.
- The site's hand-written fragments, components and scripts.

## Git workflow

- Fonts branch `advisor/010-generated-library-facts`, messages starting with `Code:`, for example `Code: the script merge compares the core's axis map with the merged font's at avar's precision`.
- Site branch `advisor/010-generated-library-facts`, one commit, one declarative sentence that says what is now true, for example `Share previews play the hello film without the stray c`.
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>` in both. Stage by explicit path. Do NOT push or open a PR.

## Steps

### Step 1: Record the baseline

Run `"$PY" -B tools/build_site.py --pages`, then `"$PY" -B tools/build_seo.py`.

**Verify**: the date-only check prints `0`, and `git -C "$SITE_WT" status --porcelain | /usr/bin/grep -c '^??'` prints `0`. Then run `git -C "$SITE_WT" checkout -- .`.

### Step 2: The sources sentence prints a recorded date or nothing

In `render()`, change the `sources` branch so the sentence depends on a third item in the block:

```python
        elif kind == "sources":
            # the date an entry of typefaces.json was checked; no date, no sentence
            checked = f"The sources were checked on {b[2]}." if len(b) > 2 and b[2] else ""
            h.append('<div class="lib-sources"><b>Sources</b><ul>' + "".join(f'<li><a href="{u}" rel="nofollow noopener">{html.escape(u)}</a></li>' for u in b[1])
                     + "</ul>" + (f"<p>{checked}</p>" if checked else "") + "</div>")
            m.append("**Sources**\n\n" + "\n".join(f"- {u}" for u in b[1]) + (f"\n\n{checked}" if checked else ""))
```

On line 408 pass the date: `("sources", [SITE_URL + (...), *other.get("sources", [])], other.get("checked"))`. Keep the first list exactly as it is.

**Verify**: `rg -n 'TODAY' tools/build_seo.py` shows only line 34 and the sitemap line.

### Step 3: Ask Kevin for the checked dates

`tools/seo/typefaces.json` has no dates, and you must not invent one. Ask the operator this question and wait: "typefaces.json was written on 2026-10-15 and has not changed since. Should each of its 18 entries get `"checked": "2026-10-15"`, should I use other dates, or should the comparison pages carry no checked date?" If the answer is a date, add `"checked": "<date>"` as the last key of each entry it applies to and change nothing else in the file. If the answer is no date, or you cannot ask, leave the file unchanged, say so in your report and continue. The pages then print no sentence, which is true.

**Verify**: `"$PY" -B -c "import json; d=json.load(open('tools/seo/typefaces.json')); print(len(d), sorted({len(t) for t in d}))"` prints `18 [13]` when no date was added, or `18 [14]` when every entry got one.

### Step 4: A page keeps its date until what it says changes

In `tools/build_site.py`, add `import functools` to the imports, and add these helpers above `emit()`:

```python
STAMP = re.compile(r"\?v=[0-9a-f]{10}")  # an asset's content hash in its address


@functools.lru_cache(maxsize=None)
def fonts_date() -> str:
    """The day the committed fonts last changed, for the family's dateModified; today when git cannot say."""
    try:
        day = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", "fonts"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        day = ""
    return day or time.strftime("%Y-%m-%d")


def page_date(rec: dict) -> str:
    """The dateModified of a record's own page node, or "" when it has none."""
    return next((node.get("dateModified", "") for node in rec.get("graph", []) if str(node.get("@id", "")).endswith("#page")), "")


def content_key(rec: dict) -> str:
    """What a page says, without the hashes in its asset addresses: two records with one key are the same page."""
    return STAMP.sub("?v=", json.dumps([rec.get(k) for k in ("title", "description", "head", "main", "tail")], ensure_ascii=False))


def record_date(here: str) -> str:
    """The day the page at `here` last changed, read from its record; today for a page with no record yet."""
    out = SITE / "content" / "pages" / (("index" if here == "/" else here.strip("/")) + ".json")
    return (page_date(json.loads(out.read_text())) if out.exists() else "") or time.strftime("%Y-%m-%d")
```

In `emit()`, replace the single `out.write_text(json.dumps(record(page, meta, stamps), ...))` line of the record branch with:

```python
        new = record(page, meta, stamps)
        if out.exists():
            old = json.loads(out.read_text())
            if page_date(old) and content_key(old) == content_key(new):
                for node in new["graph"]:
                    if str(node.get("@id", "")).endswith("#page"):
                        node["dateModified"] = page_date(old)  # the page says what it said, so it keeps its date
        out.write_text(json.dumps(new, ensure_ascii=False, separators=(",", ":")))
```

On line 859 (in `base_graph`) change `"dateModified": facts["date"]` to `"dateModified": fonts_date()`. Leave line 917 as it is.

In `tools/build_seo.py`, add `record_date` to the `from build_site import (...)` list, change the sitemap line to use `<lastmod>{record_date(path)}</lastmod>`, delete line 34 (`TODAY = ...`), and delete `import time` if `rg -n '\btime\.' tools/build_seo.py` prints nothing. Before the line that writes `build/og.json` (line 840), add `(ROOT / "build").mkdir(exist_ok=True)`.

**Verify**: `rg -n 'TODAY' tools/` prints nothing. Run both generator commands. Then:
- `rg -o '<lastmod>[^<]+' "$SITE_WT/public/sitemap.xml" | sort | uniq -c` prints two lines: 297 for `2026-11-07` and 18 for today. The 18 are the comparison pages, whose sources sentence changed in step 2, and their count equals `ls "$SITE_WT/content/pages/compare" | wc -l`. Before this step the same command printed one line with today's date on all 315.
- `jq -r '[.graph[] | select(."@id" | endswith("/#katagami")) | .dateModified][0]' "$SITE_WT/content/pages/about.json"` prints `2026-11-06`.

### Step 5: Curve numbers come from `data.js`

In `tools/build_seo.py`, add this helper below `companion_facts()`:

```python
def curve_numbers() -> dict:
    """The handle fraction f and the fitted exponent n of a circle's quarter arc and of each member's o,
    as data.js gives them to the About page."""
    text = (PUBLIC / "data.js").read_text()
    curves = json.loads(text[text.index("{"):text.rindex("}") + 1])["curves"]
    return {"circle": (curves["circle"]["f"], curves["circle"]["n"]), **{k: (curves[k]["outer"]["f"], curves[k]["outer"]["n"]) for k in MEMBERS}}
```

Then add `cf = curve_numbers()` as the first statement of `member_pages()` and of `guide_pages()`, and make these changes. `compare_specs()` gets its own `cf` in the code below.

- Line 221 becomes `f"Quarter arcs reach {cf['sans'][0]:.2f} of the way to their corners. The arcs of a circle reach {cf['circle'][0]:.3f}."`
- Line 227 becomes `f"Quarter arcs reach {cf['round'][0]:.2f} of the way to their corners."`
- Line 237 becomes `f"Quarter arcs reach {cf['text'][0]:.2f} of the way to their corners."` The second sentence is removed.
- Line 333 becomes the string built by this code, placed before the `return` of `compare_specs()`:

```python
    cf = curve_numbers()
    at = lambda k: round(cf[k][0], 2)  # noqa: E731
    rounder = [k for k in MEMBERS if k != "sans" and at(k) < at("sans")]
    same = [k for k in MEMBERS if k != "sans" and at(k) == at("sans")]
    arcs = f"Katagami Sans's quarter arcs reach {cf['sans'][0]:.2f} of the way to their corners, and the arcs of a circle reach {cf['circle'][0]:.3f}."
    if rounder:
        arcs += f" {members_phrase(rounder)} {'has' if len(rounder) == 1 else 'have'} rounder arcs than Katagami Sans."
    if same:
        arcs += f" {members_phrase(same)} {'has' if len(same) == 1 else 'have'} the same arcs as Katagami Sans."
```

  and the first item of that page's `notes` list becomes `arcs`.
- Line 517's rows become `[["Circle", f"{cf['circle'][0]:.3f}", f"{cf['circle'][1]:.2f}"], *[[FAMILY[k], f"{cf[k][0]:.2f}", f"{cf[k][1]:.2f}"] for k in ("text", "round", "sans")]]`.
- Line 518 becomes `("p", "A larger f reaches further toward the corner and reads as squarer. The exponent n is that of the superellipse that fits the arc most closely.")`.

**Verify**: run `"$PY" -B tools/build_seo.py`, then:
- `sed -n '8,12p' "$SITE_WT/public/learn/squared-curves.md"` shows the rows `Circle | 0.552 | 2.00`, `Katagami Text | 0.59 | 2.12`, `Katagami Round | 0.69 | 2.48` and `Katagami Sans | 0.73 | 2.65`.
- `rg -n 'rounder arcs' "$SITE_WT/public/compare/katagami-vs-inter.md"` shows `Katagami Round, Text and Serif have rounder arcs than Katagami Sans. Katagami Mono has the same arcs as Katagami Sans.`
- `rg -l 'No other member has rounder|other Katagami members are rounder' "$SITE_WT/public" "$SITE_WT/content"` prints nothing, and `rg -n 'log2' "$SITE_WT/public/learn/squared-curves.md"` prints nothing.

### Step 6: The ligature list comes from `tools/build_mono.py`

Add `import ast` to the imports of `tools/build_seo.py` and this helper below `curve_numbers()`:

```python
def code_ligatures() -> list[str]:
    """Katagami Mono's code ligatures as typed, shortest first, read from tools/build_mono.py without importing it."""
    tree = ast.parse((ROOT / "tools" / "build_mono.py").read_text())
    ligatures = next(ast.literal_eval(node.value) for node in tree.body
                     if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "LIGATURES")
    typed = {"equal": "=", "exclam": "!", "hyphen": "-", "greater": ">", "less": "<"}
    return sorted(("".join(typed[g] for g in keys) for keys, _, _ in ligatures), key=len)
```

Line 251 becomes `f"Code ligatures for {and_list(code_ligatures())} are off until you turn on dlig, and every character keeps its own cell."` Line 575 becomes ``f"Its cell is 1,280 units wide, which is 0.625 em. Code ligatures for {and_list([f'`{lig}`' for lig in code_ligatures()])} stay off until you turn on `dlig`, and each character in a ligature keeps its own cell."``

**Verify**: `"$PY" -B -c "import sys; sys.path.insert(0, 'tools'); import build_seo; print(build_seo.code_ligatures())"` prints `['->', '<-', '=>', '!=', '==', '>=', '<=', '===', '!==']`. After the next generator run, `rg -n 'Code ligatures for' "$SITE_WT/public/katagami-mono.md"` shows `Code ligatures for ->, <-, =>, !=, ==, >=, <=, === and !== are off until you turn on dlig, and every character keeps its own cell.`

### Step 7: The home description gives Mono its own range

In `tools/build_site.py` line 812, replace the f-string with:

```python
                   f"Katagami is a free, open-source type family with five members: Sans, Round, Text, Serif and Mono. Each member is a variable roman and Italic. Weights run from {WEIGHTS['sans'].replace(' ', ' to ')} in Sans, Round, Text and Serif and from {WEIGHTS['mono'].replace(' ', ' to ')} in Mono. The family sets {SCRIPT_COUNT} scripts plus Chinese, Japanese and Korean.",
```

**Verify**: run both generator commands. `sed -n '3p' "$SITE_WT/public/llms.txt"` contains `Weights run from 100 to 900 in Sans, Round, Text and Serif and from 100 to 700 in Mono.` and `rg -l 'with weights from 100 to 900' "$SITE_WT/public" "$SITE_WT/content"` prints nothing.

### Step 8: Check the whole diff, then commit both sides

Run both generator commands one last time, then a second time.

**Verify**:
- The second run changes nothing: `git -C "$SITE_WT" status --porcelain | shasum` gives the same value before and after it, and `rg -o '<lastmod>[^<]+' "$SITE_WT/public/sitemap.xml" | sort | uniq -c` is unchanged.
- The sitemap now has two dates. Today's date appears on about 23 addresses: the home page, the 18 comparison pages, `/katagami-text`, `/katagami-mono`, `/learn/squared-curves` and `/learn/fonts-in-coding-agents`. Every other address keeps `2026-11-07`. `rg -c '<lastmod>2026-11-07' "$SITE_WT/public/sitemap.xml"` prints a number of at least 285.
- `git -C "$SITE_WT" status --porcelain | /usr/bin/grep -v -E '^ M (content|public)/' | wc -l` prints `0`.
- All Python files parse: `for f in build_site build_seo; do "$PY" -B -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "tools/$f.py" || echo "BAD $f"; done` prints nothing.

Commit the fonts worktree with a `Code:` message. In the site worktree run `git add content public` and commit with one sentence, for example `Library pages take their curve numbers, ligature list and dates from the fonts`.

## Test plan

Neither repository has a test suite. The verification commands above are the tests. Three of them are regression cases for this plan's faults: the sitemap keeps old dates on unchanged pages, a second run changes nothing, and the three wrong sentences no longer appear anywhere under `public/` or `content/`. If `tools/check.py` exists in the fonts repository when you run this plan, run `"$PY" -B tools/check.py` and expect it to pass.

## Done criteria

ALL must hold:

- [ ] `rg -n 'TODAY' tools/` prints nothing.
- [ ] `rg -l 'No other member has rounder|other Katagami members are rounder|with weights from 100 to 900' "$SITE_WT/public" "$SITE_WT/content"` prints nothing.
- [ ] A comparison page prints "The sources were checked on" only with a date that is in `tools/seo/typefaces.json`.
- [ ] Two generator runs in a row leave the site worktree byte for byte the same.
- [ ] `git status --porcelain` in the fonts worktree lists only `tools/build_seo.py`, `tools/build_site.py` and, with Kevin's dates, `tools/seo/typefaces.json`.
- [ ] Both branches have their commits, and nothing is pushed.
- [ ] `plans/README.md` status row updated.

## STOP conditions

Stop and report back if:

- The code at the lines in "Current state" does not match the excerpts.
- The baseline in step 1 does not print `0`, or it leaves untracked files in the site worktree. The committed site then differs from what the generators write, and this plan cannot tell its own changes apart.
- `public/data.js` has no `curves` object, or a member lacks `outer`.
- `code_ligatures()` raises a `KeyError`. `LIGATURES` then uses a glyph name this plan does not map, and the mapping needs a decision.
- `tools/build_seo.py` runs for more than 20 minutes.
- A verification fails twice after a reasonable fix attempt.
- You are about to write a checked date that Kevin did not give.

## Maintenance notes

- A page's date now changes only when its title, description, head, main or tail changes. A new asset hash alone does not change it. Anyone who adds a field that readers see must add it to `content_key()`.
- The family's `dateModified` is the day `fonts/` last changed in git. A release that changes no font file leaves it alone.
- `checked` in `tools/seo/typefaces.json` is a promise that a person or an agent opened the entry's sources that day. Update it only with the facts.
- The sentence about the superellipse formula is gone because the table's n is a fit and the formula is an approximation. Kevin should read the replacement sentence, since it is new copy.
- The first sentence of the home description keeps its colon, which predates this plan. Kevin's copy rules would have it rewritten, and that is his call.
- `README.md` line 88 still lists five ligatures. Plan 012 owns that line.
- The first site commit after this plan touches every record once, because the home description inside each page's structured data changes.
