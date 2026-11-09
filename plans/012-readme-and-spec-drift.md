# Plan 012: The README and SPEC describe the Katagami that ships

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**: `git diff --stat b648dbb..HEAD -- README.md SPEC.md tools/readme.mjs tools/kerf_build/profiles.py tools/build_sans.py tools/build_mono.py`
> If any of these changed since this plan was written, compare the
> "Current state" excerpts against the live files before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P3
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none. `plans/011-pin-and-declare-build-inputs.md` owns the README's "Building" section, so this plan leaves that section alone.
- **Category**: docs
- **Repository**: `Kevin-Liu-01/Katagami` (public), local checkout `~/repos/Katagami`
- **Planned at**: commit `b648dbb`, 2026-11-09

## Why this matters

`SPEC.md` promises that every number in it is a constant in the build code, and agents read it and the README before they touch the build. Several statements no longer match the fonts that ship. The README still gives Katagami Serif the beaks that were replaced on 2026-10-25. SPEC calls Serif a slab in one line and says it must not read as a slab in another. SPEC gives Mono's capital widths as a reference font's measurements where the build uses smaller targets. This plan corrects the text. It changes no behaviour and no font.

## Current state

All paths are relative to the repository root. Each item gives the text as it stands at `b648dbb` and the evidence that it is wrong.

1. **`README.md:88`, Mono's ligatures.** The line reads: "Katagami Mono adds code ligatures for `->`, `=>`, `!=`, `==` and `>=` (`dlig`), and each character in a ligature keeps its own cell." The build defines nine, `tools/build_mono.py:104-114`:

   ```python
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
   ```

   `SPEC.md:240` lists all nine: "`->`, `<-`, `=>`, `!=`, `==`, `===`, `!==`, `>=` and `<=`".

2. **`README.md:134`, Serif's terminals.** The Serif bullet contains: "Lowercase heads are triangular, the arms of E, F, L, T and Z take short vertical serifs, curved terminals (C, G, S, c, s, a, e, the figures) and the ends of r, f, t, j and y take vertical beaks as thick and as long as the serifs, and every point moves 0.6 of the way to its height in the next lighter master at Regular and 0.3 at Black, which thins the horizontals." The beaks were replaced by facets in commit `6fd796e` (2026-10-25), and C and S became plain cuts in `1ffda5b` (2026-10-26). The code today, `tools/build_sans.py:1652-1656`:

   ```python
   FACET = 0.45  # the facet's height, as a share of the cut's length (about a stem serif's thickness at Regular and Black)
   RIGHT_EXITS = False  # whether a stroke rising out at the foot of a letter's right side (c, C, e, t) takes a facet
   # letters whose curved ends both stay a level cut, the way C's foot already ends: C, S, c, s and G,
   # the letters and signs drawn the same way, and the reversed C; their alternates and small capitals follow
   PLAIN_ENDS = set("CSСЅЄЭϹ€" "csєᶜˢʗ" "Gɢ" "Ↄↄɔ")
   ```

   `SPEC.md:224` says the same: the ends of curved strokes "keep Text's cut and take a small facet at its outer corner", for "the tops of a, 2, 3, 6 and ?, the hook of f and the feet of g, 3, 5 and 9", while "The arm of r, the tails of j and y and the flag of 1 keep Text's cut without a facet" and "both ends of C, S, c, s and G" stay plain.

3. **`README.md:188`, the Status paragraph.** It lists "even spacing and beaks on its curved terminals" among what Katagami gained. The same correction applies.

4. **`README.md:163-184`, the Repository table.** It has no row for `tools/qa.sh`, `tools/proof.py`, `tools/serif_lab/` (15 scripts), `tools/stills.mjs`, `tools/readme_shrink.py`, `tools/kerf_build/cjk.py`, `tools/kerf_build/contours.py` or `tools/kerf_build/missing.py`. All eight exist. The table's cells are short fragments, some with a colon, such as "the built fonts: a variable roman and Italic TTF per member and per CJK companion". New rows match that style.

5. **`README.md:66` and `tools/readme.mjs:61-66`, the scripts image.** The alt text says "each of the 22 scripts and the four CJK companions". `tools/readme.mjs` draws 22 script tiles and 4 CJK tiles. The family sets 31 scripts: 3 drawn and 28 merged (`README.md:69-70`). The nine scripts that 0.2 added have no tile: Tifinagh, Ol Chiki, Coptic, Tibetan, Hanifi Rohingya, N'Ko, Thaana, Vai and Canadian syllabics. The list ends today with:

   ```js
       ["Khmer", "ខ្មែរ"], ["Georgian", "ქართული"], ["Armenian", "Հայերեն"], ["Ethiopic", "አማርኛ"], ["CJK SC", "简体中文"], ["CJK TC", "繁體中文"],
       ["CJK JP", "日本語"], ["CJK KR", "한국어"]].map(([s, w]) => `<div><div class="tag">${s}</div><div class="x">${w}</div></div>`).join("")}</div>`,
   ```

   The PNG files in `docs/readme/` and the copies in `docs/google-fonts/katagamicjk*/article/` are drawn by `node tools/readme.mjs` from a running website. Redrawing them is out of scope here. See Maintenance notes.

6. **`SPEC.md:8`.** The line reads "- **Katagami Serif**, Katagami Text with flat slab serifs." `SPEC.md:221` says Black's serif thickness was chosen "so Black reads as a bold text face and not a slab", and the README's member table calls them "rectangular serifs".

7. **`SPEC.md:19`.** The line reads "1. **One skeleton.** Both members share units per em, vertical metrics, curve shape, terminals and punctuation. Text set in Katagami Sans with code in Katagami Mono must look like one family." It dates from the time of two members. Today there are five. All ten member files share 2048 units per em and the line metrics 1984 and -494 (read from the `head`, `hhea` and `OS/2` tables of the files in `fonts/`). Curve shape differs by member, for example a squaring of 0.36 in Sans and 0.24 in Round.

8. **`SPEC.md:143`, Mono's width targets.** The line contains "capitals 0.74, round capitals 0.79". The build uses 0.70 and 0.75, `tools/build_mono.py:69-73`:

   ```python
   # A monospace reads evenly when its letters fill the cell evenly (Berkeley
   # Mono: n 0.70, o 0.75, H 0.74, O 0.79 of the cell). Letters move toward
   # these ink widths, keeping KEEP_NATURAL of their own width so the alphabet
   # does not turn uniform.
   TARGET = {"lower": 0.69, "lower_round": 0.74, "upper": 0.70, "upper_round": 0.75, "figure": 0.72}
   ```

   The comment shows that 0.74 and 0.79 are the reference font's measured H and O. The SPEC is wrong and the code is right. Changing the code would refit every capital of Katagami Mono, which is a glyph change that needs Kevin's approval on a proof. This plan changes the SPEC only.

9. **`SPEC.md:276-312`, Quality checks.** The section is a history. Its last entry (`SPEC.md:312`) is the fontbakery run on the 18 files of 1.1. Version 1.2 changed Serif's small capitals, and no run on 1.2 is recorded. Earlier paragraphs carry figures that later ones supersede without saying so: "the 60 characters Inter does not have" and "601 letters have small capitals" at line 291 against 93 and 620 at lines 244 and 238, and "an unregistered vendor ID (KERF)" at line 300 against KATA at line 293.

10. **`tools/kerf_build/profiles.py:132-135`.** The comment above the Serif profile reads:

    ```python
    # Katagami Text with bracketed serifs, after NewsSerif, kept close to Text:
    # Text's outlines and widths with moderate contrast, serifs that run flat to a
    # short flat end and curve back into the stroke, lowercase heads cut on a slant,
    # and spurs on arms and level terminals. SPEC.md, Katagami Serif.
    ```

    `SPEC.md:216` says Serif is "after Signifier", heads are triangular (`SPEC.md:222`) and the terminals take facets, not spurs.

11. **`tools/build_sans.py:1447-1448`.** The `cut_serifs` docstring says "Toward Thin and Black the reach scales with the stem to the power 0.15." The constant at line 1326 is `SERIF_REACH_POWER = (0.3, 0.0)  # toward Thin and toward Black, a serif's reach scales with the stem to this power`.

Rules for every sentence a reader sees in `README.md` and `SPEC.md`: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, and no dashes. Use the replacement text below word for word.

## Environment

- Work in a new git worktree on branch `advisor/012-readme-and-spec-drift`. Never edit the main checkout at `~/repos/Katagami`.
- A fresh worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours, and this plan needs none of them. If a later instruction asks for one, it needs Kevin's go-ahead first, and `df -h /System/Volumes/Data` must show at least 30 GB free.
- Any site generator run from a fonts worktree needs `KATAGAMI_SITE=<absolute path of a Katagami-Website worktree>`. This plan runs none, and it does not run `node tools/readme.mjs`.
- Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Python | `~/repos/Katagami/.venv/bin/python -B` (called `$PY` below) | runs with fontTools |
| Python syntax | `$PY -c "import ast,sys; [ast.parse(open(f).read()) for f in sys.argv[1:]]" tools/build_sans.py tools/kerf_build/profiles.py` | exit 0, no output |
| JavaScript syntax | `node --check tools/readme.mjs` | exit 0, no output |
| Find text | `rg -n -F '<text>' <file>` | the lines that contain it |

## Scope

**In scope** (the only files you should modify):
- `README.md`: line 88, the Serif bullet at line 134, the Status paragraph at line 188, and the Repository table
- `SPEC.md`: lines 8, 19 and 143, and one new paragraph in "Quality checks"
- `tools/readme.mjs`: the list of script tiles
- `tools/kerf_build/profiles.py`: the comment above `SERIF`
- `tools/build_sans.py`: one sentence of the `cut_serifs` docstring

**Out of scope** (do NOT touch, even though they look related):
- `TARGET` in `tools/build_mono.py` and every other constant. This plan changes words, not numbers in code.
- The README's "Building" section. `plans/011-pin-and-declare-build-inputs.md` owns it.
- The alt text at `README.md:66` and in `docs/google-fonts/katagamicjk*/article/ARTICLE.en_us.html`, and every PNG. They change together with the redrawn images. See Maintenance notes.
- `SPEC.md:263` (the Windows clipping box) and the "Dotted circle" section. Plans 015 and 009 own them.
- The history paragraphs of "Quality checks" below the new paragraph. They stay as written.
- The website repository.

## Git workflow

- Branch: `advisor/012-readme-and-spec-drift`
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. Messages start with `Code:`, `Docs:` or `Fonts:`, for example "Docs: the README and SPEC for version 1.2, whose Serif small capitals are as heavy as its lowercase".
- Two commits. `README.md` and `SPEC.md` go in a `Docs:` commit. The three files under `tools/` go in a `Code:` commit.
- Stage by explicit path. Do NOT push or open a PR unless the operator instructed it.

## Steps

### Step 1: Correct the README's prose

In `README.md`:

- Line 88. Replace "Katagami Mono adds code ligatures for `->`, `=>`, `!=`, `==` and `>=` (`dlig`), and each character in a ligature keeps its own cell." with "Katagami Mono adds code ligatures for `->`, `<-`, `=>`, `!=`, `==`, `===`, `!==`, `>=` and `<=` (`dlig`), and each character in a ligature keeps its own cell."
- Line 134. Replace the sentence quoted in item 2 of "Current state" with these four sentences: "Lowercase heads are triangular, and the arms of E, F, L, T and Z take short vertical serifs. The ends of curved strokes that the serifs leave bare, such as the top of a, the hook of f and the foot of g, keep Text's cut and take a small square facet at the outer corner. C, G, S, c and s, the arm of r and the tails of j and y keep Text's plain cut. Every point moves 0.6 of the way to its height in the next lighter master at Regular and 0.3 at Black, which thins the horizontals." Leave the sentences before and after it in that bullet as they are.
- Line 188. Replace "even spacing and beaks on its curved terminals" with "even spacing and small facets on its curved terminals".

**Verify**:
- `rg -c "beaks" README.md` prints nothing and exits 1, because no line matches.
- `rg -c -F '`===`, `!==`' README.md` prints `1`.
- `rg -c "take a small square facet at the outer corner" README.md` prints `1`.

### Step 2: Complete the README's Repository table

In the table under "## Repository", add these rows. Put the three `kerf_build` rows directly after the `tools/kerf_build/terminal.py` row. Put the other four directly after the `tools/og.mjs`, `tools/readme.mjs` row.

```markdown
| `tools/kerf_build/missing.py` | the 93 characters Inter has no glyph for, the anchors their accents need and the soft-dotted rule |
| `tools/kerf_build/cjk.py` | the table work of the CJK companions: Katagami Sans's Latin on the CJK weight axis, its merge and the glyph names |
| `tools/kerf_build/contours.py` | contour repairs on a finished font: segments two contours share, duplicate contours and points |
```

```markdown
| `tools/stills.mjs`, `tools/readme_shrink.py` | the website's stills, and the README images reduced in size |
| `tools/qa.sh` | fontbakery's Google Fonts profile on the built fonts, one member at a time |
| `tools/proof.py` | comparison proof sheets, written to `build/proofs/` |
| `tools/serif_lab/` | the lab Katagami Serif's terminals were designed in: sheets from pickled masters, with no font build |
```

**Verify**: `rg -c "tools/qa.sh|tools/proof.py|tools/serif_lab/|tools/stills.mjs|kerf_build/missing.py|kerf_build/cjk.py|kerf_build/contours.py" README.md` prints `7`.

### Step 3: Correct the three SPEC lines

In `SPEC.md`:

- Line 8. Replace "- **Katagami Serif**, Katagami Text with flat slab serifs." with "- **Katagami Serif**, Katagami Text with rectangular serifs and moderate contrast."
- Line 19. Replace the whole line with: "1. **One skeleton.** The five members share units per em and line metrics and start from the same outlines. Katagami Sans and Katagami Mono also share curve shape, terminals and punctuation. Text set in Katagami Sans with code in Katagami Mono must look like one family."
- Line 143. Replace "capitals 0.74, round capitals 0.79" with "capitals 0.70, round capitals 0.75". Change nothing else on that line.

**Verify**:
- `rg -c "flat slab serifs|Both members share|capitals 0.74, round capitals 0.79" SPEC.md` prints nothing and exits 1.
- `rg -c "capitals 0.70, round capitals 0.75" SPEC.md` prints `1`.
- `rg -c "The five members share units per em and line metrics" SPEC.md` prints `1`.
- `rg -n '"upper": 0.70, "upper_round": 0.75' tools/build_mono.py` prints line 73, which proves the code was not touched and agrees with the new text.

### Step 4: Add the nine missing script tiles to `tools/readme.mjs`

In the `scripts:` card, insert nine tiles between the `["Ethiopic", "አማርኛ"]` tile and the `["CJK SC", "简体中文"]` tile. Keep the array's formatting. The tiles, in SPEC's order:

```js
["Tifinagh", "ⵜⴰⵎⴰⵣⵉⵖⵜ"], ["Ol Chiki", "ᱥᱟᱱᱛᱟᱲᱤ"], ["Coptic", "ⲙⲉⲧⲣⲉⲙⲛⲭⲏⲙⲓ"], ["Tibetan", "བོད་སྐད་"], ["Hanifi Rohingya", "𐴌𐴗𐴥𐴝𐴙𐴚𐴒𐴙𐴝"],
["N'Ko", "ߒߞߏ"], ["Thaana", "ދިވެހި"], ["Vai", "ꕙꔤ"], ["Canadian syllabics", "ᐃᓄᒃᑎᑐᑦ"],
```

Six of these words are the languages' own names in the website's map data: Tamazight, Santali, Tibetan, Rohingya, N'Ko and Vai. The map data has no own name for Coptic, Divehi or Inuktitut, so those three words were chosen for this plan. Their code points are U+2C99 U+2C89 U+2CA7 U+2CA3 U+2C89 U+2C99 U+2C9B U+2CAD U+2C8F U+2C99 U+2C93 for Coptic, U+078B U+07A8 U+0788 U+07AC U+0780 U+07A8 for Thaana, and U+1403 U+14C4 U+1483 U+144E U+1450 U+1466 for Canadian syllabics. Name these three words in your report so Kevin can confirm them before the images are redrawn.

**Verify**:
- `node --check tools/readme.mjs` exits 0.
- This check prints `35 tiles, 31 scripts, 4 CJK companions, not covered: []`:

```bash
$PY - <<'EOF'
import re
from fontTools.ttLib import TTFont
src = open("tools/readme.mjs", encoding="utf-8").read()
block = src[src.index("scripts: (t) =>"):src.index(".sc{display:grid")]
tiles = re.findall(r'\["([^"]+)", "([^"]+)"\]', block)
cmap = TTFont("fonts/sans/KatagamiSans[wght].ttf", lazy=True).getBestCmap()
own = [(tag, word) for tag, word in tiles if not tag.startswith("CJK")]
missing = [(tag, word) for tag, word in own if not all(ord(c) in cmap for c in word)]
print(len(tiles), "tiles,", len(own), "scripts,", len(tiles) - len(own), "CJK companions, not covered:", missing)
EOF
```

At `b648dbb` the same check prints `26 tiles, 22 scripts, 4 CJK companions, not covered: []`.

### Step 5: Correct the two code comments

- `tools/kerf_build/profiles.py`. Replace the four comment lines quoted in item 10 with:

  ```python
  # Katagami Text with rectangular serifs, after Signifier's design notes, kept
  # close to Text: Text's outlines with moderate contrast, serifs that end square
  # and meet the stroke's own side in a short bracket, triangular heads on lowercase
  # stems, vertical serifs on arms, and a small facet on the curved terminals the
  # serifs leave bare. SPEC.md, Katagami Serif.
  ```

- `tools/build_sans.py`, in the `cut_serifs` docstring. Replace the sentence "Toward Thin and Black the reach scales with the stem to the power 0.15." with "Toward Thin the reach scales with the stem to the power 0.3 and toward Black to the power 0 (SERIF_REACH_POWER)." The sentence spans two lines. Keep the docstring's indentation and wrap near the same width.

**Verify**:
- `rg -c "after NewsSerif" tools/kerf_build/profiles.py` and `rg -c "power 0.15" tools/build_sans.py` each print nothing and exit 1.
- `rg -n "SERIF_REACH_POWER = \(0.3, 0.0\)" tools/build_sans.py` prints one line, which proves the constant was not touched.
- The Python syntax command from "Commands you will need" exits 0.
- `git diff --stat` lists only comment and docstring lines in these two files. Read the diff and confirm that no line of code changed.

### Step 6: Commit Steps 1 to 5

Make the `Docs:` commit with `README.md` and `SPEC.md`, and the `Code:` commit with the three `tools/` files. Suggested messages: "Docs: the README and SPEC say what ships, with Serif's facets, Mono's nine ligatures and its capital targets" and "Code: the scripts image lists all 31 scripts, and two comments on Serif say what the code does".

**Verify**: `git status --short` prints nothing.

### Step 7: STOP, ask Kevin about fontbakery on 1.2, then add one paragraph

Ask Kevin this question and wait for the answer: "Was fontbakery run on the 1.2 files? If it was, which files, and how many FAIL, ERROR and WARN did each report?" Do not run fontbakery yourself.

Then add one new paragraph to `SPEC.md`, directly after the paragraph at line 278 that begins "`tools/finish.py` runs last on every built file." and before the table.

- If Kevin says no run was made, or he does not know, add exactly:

  > The latest run recorded here is on the 18 files of version 1.1, and none of them has a FAIL or an ERROR. Version 1.2 changed the small capitals of Katagami Serif, and no run on its files is recorded here. The table and the paragraphs below are a history in the order the rounds happened. A later paragraph can supersede a figure in an earlier one, such as the 60 built characters that became 93, the 601 small capitals that became 620 and the vendor ID KERF that became KATA.

- If Kevin gives results for 1.2, replace the first two sentences with one sentence that states his numbers and nothing more, in this shape: "The latest run recorded here is on the `<N>` files of version 1.2, and `<his result>`." Keep the third and fourth sentences as written above. If his answer does not fit that shape, STOP and show him your draft.

Commit `SPEC.md` with a `Docs:` message, for example "Docs: SPEC says which fontbakery run is the latest and that the checks section is a history".

**Verify**: `rg -c "The table and the paragraphs below are a history in the order the rounds happened" SPEC.md` prints `1`, and `git status --short` prints nothing.

## Test plan

- This plan changes prose, one list in a script and two comments. There is nothing to unit test.
- The check in Step 4 proves that every script tile can be set in Katagami Sans.
- Run all verification commands of Steps 1 to 5 once more after the last commit. Each must still give its expected result.
- `rg -c '[\x{2013}\x{2014}]' README.md SPEC.md` prints nothing and exits 1, as it does at `b648dbb`. This proves no dash was introduced.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `rg -c "beaks" README.md` exits 1
- [ ] `rg -c "flat slab serifs|Both members share|capitals 0.74, round capitals 0.79" SPEC.md` exits 1
- [ ] `rg -c "after NewsSerif" tools/kerf_build/profiles.py` and `rg -c "power 0.15" tools/build_sans.py` exit 1
- [ ] The Step 4 check prints `35 tiles, 31 scripts, 4 CJK companions, not covered: []`
- [ ] `node --check tools/readme.mjs` and the Python syntax command exit 0
- [ ] `rg -c "The table and the paragraphs below are a history" SPEC.md` prints `1`
- [ ] `rg -c '[\x{2013}\x{2014}]' README.md SPEC.md` exits 1
- [ ] `git diff --name-only <the commit this branch started from>..HEAD` lists only `README.md`, `SPEC.md`, `tools/readme.mjs`, `tools/kerf_build/profiles.py` and `tools/build_sans.py`
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- A line named in "Current state" does not contain the quoted text. The file has drifted.
- `rg -n "FACET = 0.45|PLAIN_ENDS = " tools/build_sans.py` does not print two lines. The Serif terminals then changed again, and the README text in Step 1 may be wrong.
- `TARGET` in `tools/build_mono.py` no longer holds 0.70 and 0.75 for capitals. Report the values and change nothing in SPEC line 143.
- You find yourself changing a number or a line of code in `tools/`. This plan changes comments, one docstring sentence and one list of tiles.
- Kevin has not answered the question in Step 7. Leave Step 7 undone, mark the plan IN PROGRESS in the index and report that Steps 1 to 6 are committed.
- A replacement would need a colon, a semicolon, an aside or a dash in the middle of a sentence of the README or SPEC.

## Maintenance notes

- **Follow-up, the scripts image.** After this plan, `tools/readme.mjs` draws 35 tiles but the committed PNGs still show 26. Redrawing needs a running website and the tool dependencies that `plans/011-pin-and-declare-build-inputs.md` documents. It writes `docs/readme/scripts-light.png` and `scripts-dark.png`, and the four copies in `docs/google-fonts/katagamicjk*/article/` must be replaced as well. In the same commit as the new images, change the alt text at `README.md:66` and in the four `ARTICLE.en_us.html` files to: "The name of a language in each of the 31 scripts and the four CJK companions, set in Katagami Sans". Kevin should confirm the Coptic, Thaana and Canadian syllabics words first.
- **Follow-up, the website.** The site's library pages paraphrase the README and SPEC. The site's Mono page also lists five ligatures, from `tools/build_seo.py:251`. `plans/010-generated-library-facts.md` covers the generated copy.
- `plans/009-serif-dotted-circle.md` adds two sentences to SPEC's "Dotted circle" section and `plans/015-windows-clipping-box-all-masters.md` changes one sentence at `SPEC.md:263`. Neither overlaps the lines this plan edits. All three touch `SPEC.md`, so the later ones may need a rebase. `plans/006-one-command-checks.md` adds a `tools/check.py` row to the README's Repository table after the `tools/logo.py` row, which is a different place from the rows added here.
- Mono's capital targets are 0.70 and 0.75 in code. If Kevin ever wants the reference's 0.74 and 0.79, that is a design change to every Mono capital and needs a proof.
- A reviewer should read the new Serif sentences in the README against `SPEC.md:224` and confirm that each named letter is in the right group.
- The next release should add its own fontbakery result to "Quality checks" and update the new first paragraph, so the section's opening always names the latest run.
