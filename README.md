<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/katagami-logo-dark.svg">
    <img src="docs/logo/katagami-logo.svg" alt="Katagami" height="79">
  </picture>
</p>

<p align="center">
  A free type family in five members that share one skeleton.<br>
  <a href="https://katagami.kevinliu.studio">Site</a> ·
  <a href="https://katagami.kevinliu.studio/glyphs">Glyphs</a> ·
  <a href="https://katagami.kevinliu.studio/features">Features</a> ·
  <a href="https://katagami.kevinliu.studio/map">Map</a> ·
  <a href="https://katagami.kevinliu.studio/convert">Font-ify</a> ·
  <a href="https://katagami.kevinliu.studio/about">About</a> ·
  <a href="https://katagami.kevinliu.studio/faq">FAQ</a> ·
  <a href="https://katagami.kevinliu.studio/download">Download</a>
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/@katagami/fonts"><img src="https://img.shields.io/npm/v/%40katagami%2Ffonts?logo=npm&amp;label=%40katagami%2Ffonts" alt="@katagami/fonts on npm"></a>
  <a href="https://www.npmjs.com/package/@katagami/cjk"><img src="https://img.shields.io/npm/v/%40katagami%2Fcjk?logo=npm&amp;label=%40katagami%2Fcjk" alt="@katagami/cjk on npm"></a>
  <a href="OFL.txt"><img src="https://img.shields.io/badge/license-OFL--1.1-blue" alt="License: OFL-1.1"></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/hero-dark.png">
  <img src="docs/readme/hero-light.png" alt="The word Katagami in Katagami Sans, drawn as outlines with every Bézier point and handle on its ascender, cap height, x-height, baseline and descender">
</picture>

Katagami is a free, open-source type family in five members. Katagami Sans is for interfaces, Katagami Round for softer interfaces, Katagami Text for long reading, Katagami Serif for reading with serifs and Katagami Mono for code. Each member is a variable roman and a variable Italic with a weight axis, and all five set their lines on the same metrics. The four proportional members set Latin, Greek, Cyrillic and 28 more scripts, and four companion fonts add Chinese, Japanese and Korean. One stylesheet sets all 234 languages on the site's map, each in roman and Italic. The fonts are released under the SIL Open Font License 1.1, so you can use them in any product, change them and ship them.

[generaltranslation.com](https://generaltranslation.com) sets its text in Katagami Text.

The drawing above is the first thing on [the website](https://katagami.kevinliu.studio). A slider there morphs the word through all five members, Play sweeps it across the family, and every point can be dragged.

## Members

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/members-dark.png">
  <img src="docs/readme/members-light.png" alt="One line in each member: Katagami Sans, Round, Text, Serif and Mono">
</picture>

| Member | For | Weights | Glyphs | Files |
|---|---|---|---|---|
| **Katagami Sans** | Interfaces and display: squared bowls, level cuts and square punctuation | 100 to 900 | 15,375 and 15,376 | `fonts/sans/KatagamiSans[wght].ttf`, `KatagamiSans-Italic[wght].ttf` |
| **Katagami Round** | Softer interfaces: bowls squared less, every corner rounded at 0.22 stems | 100 to 900 | 15,375 and 15,376 | `fonts/round/KatagamiRound[wght].ttf`, `KatagamiRound-Italic[wght].ttf` |
| **Katagami Text** | Long reading: an x-height 0.71 of the caps and tighter spacing | 100 to 900 | 15,375 and 15,376 | `fonts/text/KatagamiText[wght].ttf`, `KatagamiText-Italic[wght].ttf` |
| **Katagami Serif** | Reading with serifs: Text with wedge serifs, sloped heads, beaked terminals and high contrast, after Geist Serif, with a two-bowl g in `ss09` | 100 to 900 | 15,384 and 15,385 | `fonts/serif/KatagamiSerif[wght].ttf`, `KatagamiSerif-Italic[wght].ttf` |
| **Katagami Mono** | Code and terminals: a 0.625 em cell, every confusable character drawn apart, opt-in code ligatures | 100 to 700 | 4,287 and 4,287 | `fonts/mono/KatagamiMono[wght].ttf`, `KatagamiMono-Italic[wght].ttf` |

The Glyphs column gives the roman's count, then the Italic's. Each Italic maps every character its roman maps.

## One set of line metrics

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/lines-dark.png">
  <img src="docs/readme/lines-light.png" alt="Five words in each of the five members, every line on the same baseline and between the same line edges at line-height normal">
</picture>

All ten member files have 2048 units per em, an ascender of 1984, a descender of −494 and no line gap. These are Inter's line metrics, and as in Inter the fonts ask apps to space lines by them (`USE_TYPO_METRICS`). A page that switches from one member to another, or from Inter to Katagami, keeps every line height. The CJK companions draw the same line at their own 1000 units per em, 969 above the baseline and 241 below, so Chinese, Japanese and Korean set on it too.

## Weights

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/weights-dark.png">
  <img src="docs/readme/weights-light.png" alt="The word Rag in nine weights, from 100 to 900, in each of the five members">
</picture>

Every weight from Thin (100) to Black (900) is a named instance, and Mono runs from Thin to Bold (700). Each has an Italic at the same weights, from Thin Italic to Black Italic. Apps that do not handle variable fonts list each weight as its own style.

## Details

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/details-dark.png">
  <img src="docs/readme/details-light.png" alt="Six details: level cuts on c, e, s, a and g; the f at three weights; the g's tail; Katagami Serif's serifs; Katagami Round's corners; Katagami Mono's 0, O, 1, l and I">
</picture>

The five members share these decisions. [SPEC.md](SPEC.md) records each one with its numbers.

## Scripts and languages

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/languages-dark.png">
  <img src="docs/readme/languages-light.png" alt="The word settings in twelve languages, English, French, German, Greek, Russian, Arabic, Hebrew, Hindi, Thai, Korean, Japanese and Chinese, all set in Katagami Sans">
</picture>

This is the word settings in twelve languages, all set from the one stylesheet in [Use it](#use-it). Katagami Sans draws the Latin, Greek and Cyrillic, the merged scripts set the Arabic, Hebrew, Hindi and Thai, and the CJK companions set the Korean, Japanese and Chinese.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/scripts-dark.png">
  <img src="docs/readme/scripts-light.png" alt="The name of a language in each of the 31 scripts and the four CJK companions, set in Katagami Sans">
</picture>

- **Drawn:** Latin, Greek and Cyrillic. The files of Katagami Sans for Google Fonts set these three alone, and the files of the GitHub release add the merged scripts.
- **Merged:** Arabic, Hebrew, Devanagari, Bengali, Gurmukhi, Gujarati, Odia, Tamil, Telugu, Kannada, Malayalam, Sinhala, Thai, Lao, Myanmar, Khmer, Georgian, Armenian, Ethiopic, Tifinagh, Ol Chiki, Coptic, Tibetan, Hanifi Rohingya, N'Ko, Thaana, Vai and Canadian Aboriginal syllabics, merged from Noto and scaled to Katagami's x-height. Tibetan comes from Noto Serif Tibetan, the only Noto Tibetan. Each proportional member maps 8,361 characters.
- **Companions:** Katagami CJK SC (7,949 characters), TC (14,325), JP (7,540) and KR (12,245), built from Frex Sans GB and IBM Plex Sans TC, JP and KR. The web stylesheet assigns them to Sans, Round, Text and Serif.

### An Italic for every script

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/italics-dark.png">
  <img src="docs/readme/italics-light.png" alt="The word settings in Latin, Greek, Cyrillic, Arabic, Hebrew, Devanagari, Thai and the CJK companions, in Katagami Sans and in Katagami Sans Italic">
</picture>

Each Italic sets every script its roman sets. A merged script's Italic is its roman slanted 9.4 degrees, as the Latin is, and the right-to-left scripts lean right like the rest. Each CJK companion has an Italic too, its roman slanted the same 9.4 degrees. The web stylesheet serves every Italic, so `<em>` sets an Italic in Arabic, Devanagari or Japanese as it does in English.

### The map

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/map-dark.png">
  <img src="docs/readme/map-light.png" alt="A world map in which every land cell is a letter of the language spoken there, set in Katagami">
</picture>

Together they set the main language of every place on the [map](https://katagami.kevinliu.studio/map), and all 234 of its languages in full. The map draws each land cell as a letter of the language spoken there, and its Globe view shades the same coverage on a globe that turns under a drag.

## Katagami Mono in the terminal

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/terminal-dark.png">
  <img src="docs/readme/terminal-light.png" alt="A coding agent's session set in Katagami Mono, with a box-drawn panel, the status symbols ⏺ ⎿ ✔ and ✻ and a Braille spinner, above all 256 Braille patterns">
</picture>

Katagami Mono draws the box-drawing and block elements, all 256 Braille patterns and the 15 status symbols that coding agents such as Claude Code print, among them ⏺︎, ⎿, ✔ and ✻, each in one cell at every weight. A session in a terminal set in Katagami Mono never falls back to another font for its panels, status symbols or spinners. Box drawing spans the full line height, so its lines join from row to row at a line height of 1.21, and the Braille dots spread evenly over the same height. [Fonts in coding agents](https://katagami.kevinliu.studio/learn/fonts-in-coding-agents) gives each terminal's setting.

## OpenType features

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/features-dark.png">
  <img src="docs/readme/features-light.png" alt="Eight OpenType features, each off and on: fractions, small capitals, slashed zero, single-story a, disambiguation, circled characters, scientific inferiors and code ligatures">
</picture>

Every member carries Inter's features with their labels, among them tabular and proportional figures, fractions, superiors and inferiors, ordinals, the slashed zero, case-sensitive forms, 16 character variants and 8 stylistic sets. Katagami adds small capitals (`smcp`, `c2sc`) for every Latin, Greek and Cyrillic letter. Katagami Mono adds code ligatures for `->`, `<-`, `=>`, `!=`, `==`, `===`, `!==`, `>=` and `<=` (`dlig`), and each character in a ligature keeps its own cell. The ligatures stay off until you turn them on. The [features page](https://katagami.kevinliu.studio/features) shows every feature off and on, with the CSS to turn it on.

## Use it

**On a computer.** Download the zip from the [download page](https://katagami.kevinliu.studio/download) or from the [latest release](https://github.com/Kevin-Liu-01/Katagami/releases/latest), or take the files from `fonts/` here, and install the `.ttf` files the way your system installs fonts. The download page has the steps for macOS, Windows and Linux. A reader who sets one language can take its package from the release, a smaller zip with the five members in Latin, Greek and Cyrillic and that language's script. English, Simplified Chinese, Traditional Chinese, Japanese, Korean, Arabic, Hebrew, the Indian languages and Thai each have one.

**On the web.** Link the stylesheet, then name the family in your CSS. Each member is one family split by script, roman and Italic, so a page downloads only the scripts and styles it shows. The files are served with `Access-Control-Allow-Origin: *`.

```html
<link rel="stylesheet" href="https://katagami.kevinliu.studio/fonts/katagami.css">
```

```css
body { font-family: "Katagami Sans", system-ui, sans-serif; }
article { font-family: "Katagami Serif", ui-serif, serif; }
code { font-family: "Katagami Mono", ui-monospace, monospace; }
.price { font-feature-settings: "tnum"; }
```

**With npm.** [`@katagami/fonts`](https://www.npmjs.com/package/@katagami/fonts) holds the same web fonts at each release's version, and [`@katagami/cjk`](https://www.npmjs.com/package/@katagami/cjk) the CJK companions, set under the names of Sans, Round, Text and Serif. Import every member, or one member, and the companions if the page sets Chinese, Japanese or Korean.

```bash
npm install @katagami/fonts @katagami/cjk
```

```js
import "@katagami/fonts";            // all five members
import "@katagami/fonts/serif.css";  // or one: sans, round, text, serif or mono
import "@katagami/cjk";              // Chinese, Japanese and Korean
```

Without a bundler, jsDelivr serves both packages at a fixed version.

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@katagami/fonts@2.0.1/katagami.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@katagami/cjk@2.0.1/cjk.css">
```

**On any page you are reading.** [Font-ify](https://katagami.kevinliu.studio/convert) shows any website set in Katagami next to the original, and its bookmarklet does the same on the page you are on.

**For an agent.** Every page on the site has a Markdown twin at the same address with `.md`, and [llms.txt](https://katagami.kevinliu.studio/llms.txt) indexes them.

## How it is made

Katagami is generated, and nothing is drawn by hand yet. Build scripts take Inter's roman and Italic sources, apply each member's transforms to their Thin, Regular and Black masters with every point kept compatible, and compile variable fonts with fontmake.

Sans, Round, Text and Serif are four profiles in [`tools/kerf_build/profiles.py`](tools/kerf_build/profiles.py), and each profile is a set of numbers for the same transforms. Sans moves the bowls of its capitals 0.36 of the way toward their corners, Round 0.24 and Text −0.02, which leaves Text's bowls a touch rounder than Inter's. Serif is Text with wedge serifs that reach 0.95 stroke widths past each stroke. Mono is fitted from Sans's masters by `tools/build_mono.py`. [SPEC.md](SPEC.md) explains every number.

```mermaid
flowchart LR
  inter["Inter sources<br/>roman and Italic<br/>Thin, Regular, Black"] --> sans["build_sans.py<br/>each member's profile"]
  sans --> fontmake["fontmake<br/>variable TrueType"]
  fontmake --> world["build_world.py<br/>28 scripts merged"]
  noto["Noto<br/>28 scripts"] --> world
  sans -- "Sans masters" --> mono["build_mono.py<br/>1280-unit cell"]
  mono --> fontmake2["fontmake"]
  plexcjk["Frex Sans GB<br/>IBM Plex Sans TC, JP, KR"] --> cjk["build_cjk.py"]
  world --> finish["finish.py<br/>names, STAT, version"]
  fontmake --> finish
  fontmake2 --> finish
  finish --> fonts[("fonts/")]
  cjk --> fonts
  fonts --> site["build_site.py, build_map.py,<br/>build_seo.py, og.mjs"]
  site --> web["katagami.kevinliu.studio"]
```

- **Sans** squares bowls toward their corners (0.36 for capitals, 0.32 for lowercase), condenses round letters so o matches n, cuts terminals level and makes punctuation square.
- **Round** squares about two thirds as far as Sans and rounds every sharp corner at 0.22 stems.
- **Text** lowers the x-height to 0.71 of the caps, tightens spacing, widens round letters and capitals, and condenses letters to 0.97 of their ink width with stems kept.
- **Serif** is Text with the details of Geist Serif cut onto its stroke ends. Each serif is a wedge: it runs 0.95 of a stem past the stroke to a fine tip, rises in a straight line to half a stem thick a quarter of the way in, and climbs the stroke's side in a curved bracket. Lowercase heads slope down to the left in one straight line from the stem's right corner, about 20 degrees at Regular. The arms of E, F, L, T and Z end in pointed beaks, the middle bars of E and F take a beak up and down, and the crossbars of t and f end in a point on the left. Straight strokes are thick and thin as a broad pen draws them: the strokes that rise to the right (the left of A, the right of V, the arm of K) are thin, and so are the stems of N, the left of M and the right of U. The leg of K stands on a serif with two wings, the leg of k, which stands close to its stem, on a serif out to the right, and the leg of R ends bare. The ends of curved strokes the serifs leave bare, such as both ends of C, S and s and the hook of f, keep Text's cut and take an upright face that runs past the cut to a beak. The tops of a and c end in a block instead: a level cut about a stem wide that the stroke meets upright. Its g keeps Text's one bowl, and the stylistic set `ss09` turns on a g with two bowls, drawn from the member's own o: a small upper bowl leaned back 7 degrees with a solid flag ear on its shoulder, a link and a wide lower loop. Every point moves 0.75 of the way to its height in the next lighter master at Regular and 0.45 at Black, which thins the horizontals to 0.4 of the stem at Regular. Inter draws d as a mirrored b, so Serif draws d out first and gives it its own serifs. Letters whose serifs would pass their sidebearings, such as v, y and A, are narrowed instead of widened, so the spacing stays even.
- **Italics** start from Inter Italic's masters. Each is stood upright by 9.4 degrees, run through its member's transforms and slanted again. Every Italic glyph is its roman's design slanted. Where Inter Italic draws a letter differently (its f, its single-storey a and others), the roman's glyph is slanted instead, and the Italic takes the roman's features and kerning. Serif Italic's serifs sit where the roman's do, and Mono Italic's box drawing and Braille stay upright. The merged scripts and the CJK companions come compiled, so `kerf_build/slant.py` slants them the same 9.4 degrees, with every outline, variation, anchor and placement.
- **Mono** fits Sans to a 1280-unit cell, keeps the stems, stretches the arms of f, t, r and J into the cell, fits Greek and Cyrillic by the same rules, and draws the box-drawing block from Unicode names. It also draws all 256 Braille patterns, U+2800 to U+28FF, and the status symbols coding agents print.
- **Thin** keeps a floor. Where squaring would thin a stroke below 0.8 of Inter's, the curve is eased back.

## Building

Python 3.11 or later, git and curl are required. The website tools also need Node.js, and the image tools need Google Chrome and `cwebp`.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock   # the exact packages that built Katagami 2.0.1
tools/build.sh                # every member, roman and Italic, and the CJK companions
tools/build.sh serif          # one member: sans, round, text, serif, mono or cjk
tools/build.sh serif-italic   # one member's Italic (or serif-roman)
tools/build.sh fetch          # only download and check the sources
```

The build fetches Inter's sources at a pinned commit into `vendor/inter` and Noto's fonts at a pinned commit into `vendor/noto`. It checks every Noto file against the SHA-256 list in `tools/noto.sha256` and stops on a file that does not match. For the CJK companions it fetches the masters of IBM Plex Sans TC, JP and KR from each release's `sources.zip` into `vendor/plex`, IBM's static Plex Sans JP and TC at a pinned commit, for the `palt` and `vpal` values IBM adds when it exports them, and Frex Sans GB's release into `vendor/frex`, each file checked against the SHA-256 in `tools/build.sh`. The build compiles each Plex font once into `build/cjk-src`, which takes from a few minutes for KR to most of an hour for JP. A proportional member took about 4 minutes on an idle machine in November 2026, most of it in the script merge, and has taken 15 to 40 minutes on a busy one. The build prints how long each stage took, in lines that begin with `timing`. Mono takes a few minutes after Sans.

Katagami Sans's editable sources are committed in [`sources/`](sources/README.md): the three UFO masters of its roman and the three of its Italic, with their designspaces and feature files. `tools/build_sans.py sans` writes them there from Inter's masters, fontmake compiles the fonts from them, and each release commits them with the fonts. `sources/README.md` gives the commands that compile them as they stand. The other members' masters are written into `build/`, which git ignores.

`tools/build.sh sans` also writes Katagami Sans for Google Fonts into `fonts/googlefonts/`: its roman and Italic in Latin, Greek and Cyrillic, without the 28 merged scripts. They are the files `docs/google-fonts/katagamisans/METADATA.pb` names. The build copies each core fontmake compiles there before the script merge, and `tools/finish.py sans --googlefonts` finishes them as `tools/finish.py sans` finishes `fonts/sans/`, so both pairs have the same names, STAT, version, style bits, line spacing and outlines, and each pair's Windows clipping box covers its own glyphs. Each release commits them with the other fonts. `tools/qa.sh googlefonts` checks them with the METADATA.pb beside them. A member gets these files when it has a METADATA.pb in `docs/google-fonts/`, and only Katagami Sans has one.

`.venv/bin/python -B tools/check.py` checks the committed fonts against the numbers in this README and in SPEC.md, and tests the build's pure helpers. It builds nothing and takes a few seconds.

After a build, these commands write the website into a checkout of its repository at `KATAGAMI_SITE`, or at `../Katagami-Website` beside this repository.

| Command | What it writes |
|---|---|
| `.venv/bin/python tools/build_site.py` | the web fonts, the site's data and a record for every page, and the download zip and the language packages in `build/release` for the GitHub release; `--pages` writes only the records, `--downloads` only the zips and `files.json`, and `--letters` only the hero's typed letters |
| `.venv/bin/python tools/build_map.py` | the map's grids and coverage figures |
| `.venv/bin/python tools/build_seo.py` | the library pages, the Markdown twins, `llms.txt`, the sitemap and `robots.txt` |
| `node tools/og.mjs` | the 1200 by 630 social cards |
| `node tools/readme.mjs` | the pictures in this README and the website's, drawn from the site served at `BASE`; `ONLY=fonts` draws only this README's, and `python3 tools/readme_shrink.py` then reduces them |

`requirements.lock` was made under Python 3.14, and `requirements.txt` lists the ten packages the build imports. `tools/qa.sh` needs fontbakery and `tools/readme_shrink.py` needs Pillow, and `.venv/bin/pip install -r requirements-dev.txt` installs both. `npm install --prefix tools` installs playwright-core for `og.mjs`, `readme.mjs` and `stills.mjs`. `CHROME` names the browser those three drive, and `BASE` names the address they read the site from, which is `http://localhost:3078` unless you set it. `tools/build_map.py` reads the world language map data from the folder that `GT_WORLD` names, and it has no default.

## Repository

| Path | Contents |
|---|---|
| `fonts/` | the built fonts: a variable roman and Italic TTF per member and per CJK companion |
| `fonts/googlefonts/` | Katagami Sans for Google Fonts: its roman and Italic in Latin, Greek and Cyrillic, without the merged scripts |
| `sources/` | Katagami Sans's editable sources: the UFO masters and designspaces of its roman and Italic, which `tools/build_sans.py` writes and fontmake compiles |
| `tools/build.sh` | fetches and checks the pinned sources, then builds every member or the one named |
| `tools/kerf_build/profiles.py` | the parameters of Sans, Round, Text and Serif |
| `tools/build_sans.py` | Inter's masters to a proportional member's, including Serif's serifs and contrast |
| `tools/build_mono.py` | Katagami Sans's masters to Katagami Mono's |
| `tools/build_world.py` | merges the 28 scripts into a member's roman or Italic and restores its metrics and feature labels |
| `tools/finish.py` | names, STAT, style bits, version, line metrics and the gasp and prep tables of the built fonts, and with `--googlefonts` of the files in `fonts/googlefonts/` |
| `tools/build_cjk.py` | the Katagami CJK SC, TC, JP and KR companions and their Italics |
| `tools/kerf_build/slant.py` | slants a compiled font for an Italic: outlines, variations, anchors and placements |
| `tools/kerf_build/outline.py` | point-preserving transforms: squaring, emboldening, stroke measurement, rounded corners |
| `tools/kerf_build/fontops.py` | glyph swaps, resizing, spacing, composite re-seating, naming |
| `tools/kerf_build/boxdraw.py` | box drawing and block elements |
| `tools/kerf_build/terminal.py` | Braille patterns and the status symbols coding agents print |
| `tools/kerf_build/missing.py` | the 108 characters Inter has no glyph for, the anchors their accents need and the soft-dotted rule |
| `tools/kerf_build/cjk.py` | the table work of the CJK companions: Katagami Sans's Latin on the CJK weight axis, its merge and the glyph names |
| `tools/kerf_build/contours.py` | contour repairs on a finished font: segments two contours share, duplicate contours and points |
| `tools/build_site.py`, `tools/build_map.py`, `tools/build_seo.py` | the website: fonts, data, pages, map, library pages and the files for search and answer engines |
| `tools/site-path.mjs` | where the website checkout is, for the Node tools that write into it |
| `tools/seo/typefaces.json` | facts about the typefaces the comparison pages name, each with its sources |
| `tools/og.mjs`, `tools/readme.mjs` | the social cards and the README pictures |
| `tools/stills.mjs`, `tools/readme_shrink.py` | the website's stills, and the README pictures reduced in size |
| `tools/qa.sh` | fontbakery's Google Fonts profile on the built fonts, one member at a time, with the member's article and license beside them; `googlefonts` checks the files in `fonts/googlefonts/` with the METADATA.pb too |
| `tools/npm_package.py` | the npm packages `@katagami/fonts` and `@katagami/cjk`, from the site's web fonts, in `build/npm` |
| `tools/proof.py` | comparison proof sheets, written to `build/proofs/` |
| `tools/confusables.py` | how alike the characters readers confuse are in each member, scored against IBM Plex Sans, and how densely each member sets |
| `tools/serif_lab/` | the lab Katagami Serif's terminals were designed in: sheets from pickled masters, with no font build |
| `tools/logo.py` | the mark: a square cut three times, whose leftover piece is the K |
| `tools/check.py` | checks the fonts in `fonts/` against the numbers in this README and in SPEC.md, against the members' Google Fonts licenses and METADATA.pb and against the version of the masters in `sources/`, and tests the build's pure helpers |
| `docs/` | the logo, the README pictures, a Google Fonts article for each family, a Google Fonts license for each member and Katagami Sans's METADATA.pb |
| `AUTHORS.txt`, `CONTRIBUTORS.txt` | the copyright holders OFL.txt names as The Katagami Project Authors, and the people who contributed |
| `SPEC.md` | every design decision and its numbers |

## Status

Katagami 2.0.1 is out. Version 1.0 was released on 4 November 2026, 1.1 and 1.2 followed on 7 November, 1.3 on 16 November, 1.4 and 1.5 on 26 November, 1.6, 1.7 and 1.8 on 28 November, 1.9 and 1.9.1 on 29 November, 1.9.2 and 1.9.3 on 8 December, 2.0 on 9 December, and 2.0.1 on 22 December. 2.0.1 gives the glyphs built on the serif I and the tailed l the advances of those letters. Since 1.9, Greek Ι, Ί and Ϊ, Cyrillic Ӏ, the Roman numerals and the small capitals of ι and ӏ had kept the plain I's advance, so in Katagami Sans, Round and Text they ran into the next letter, by 261 units in Sans at Regular. They now space as I does, and ӏ and ⅼ space as l does in Serif too. The fractions and ₲ follow the advances of Katagami's own figures and G and move by up to 72 units, and ŀ, ļ, Ģ, İ, Ị and Ḯ keep their spacing when ss03 or ss07 swaps their marks. In Katagami Mono the letters of Ⅱ, Ⅲ, Ⅳ and Ⅸ stand apart, and the numerals of several letters take one weight at Bold. An accent typed after Ĳ stands over its J, where 2.0 set it 353 units to the left. That is the only change in the CJK companions, whose glyphs are 2.0's. 2.0 fixes what a check of every glyph of 1.9.1 at every named weight found, and the causes in the build behind them. In Katagami Text and Serif the cedillas, ogoneks, dots below and commas below stay on their letters, where 1.9.3 dropped them up to 45 units off. Their stacked accents, ő and ű, the carons of ľ, ď and ť, the Greek breathings and the bars of đ, ħ and ƀ sit as low as their single accents do, 56 units lower than in 1.9.3. In Serif the upper accent of a stack no longer runs into the lower one at Black, and the Greek capitals stand clear of their breathings. A part a letter draws on its base now moves and widens with it, so the barred O's bar reaches its bowl, Θ's bar floats at every weight, Serif's ư keeps its horn at Thin, and Text's Ъ, Љ and Њ keep their arm. Ĳ and ǉ set their J and j after the serif I and the tailed l, and ť's caron stands beside the stem at Thin. Katagami Serif's ß and its capital keep the channel between bowl and stem open at Bold and Black, and æ loses a hairline spike at Light. In every Italic ɗ, ɑ, ɑ˞ and ɋ drew the roman's two-storey a, and they take the roman's single-storey drawing again. Small capitals whose counters closed at 800 and 900 are drawn open at Black. Katagami Mono's cut tails no longer cross into a crack or a spur at Bold, and a glyph whose parts fused at Bold, such as a Greek capital with a breathing, a Roman numeral, ‰ or a circled letter, takes back less weight there and keeps them apart. The letters and small capitals that 1.9.2 and 1.9.3 added take the same fixes: in Text and Serif the accents and breathings of the Greek small capitals sit 56 units lower, Ҟ, ҟ, Ᲊ and ᲊ space as К, к, Ъ and ъ do, and in Serif their bar stays inside the letter at Black. The CJK companions carry Katagami Sans's new Latin. 1.9.3 gives every Latin, Greek and Cyrillic letter a small capital in every member, 769 letters where 1.9.2 had 628. The 141 new small capitals are those Fontspector found missing: 137 for lowercase letters, such as ĸ, ℓ, ẗ, ᾳ and the IPA letters, and 4 for ϒ, ϓ, ϔ and Ɩ. The Kelvin sign, the angstrom sign, Ⅎ and ϴ take the small capitals of k, å, ⅎ and θ. Every other glyph is 1.9.2's, and the CJK companions are 1.9.2's with the new version number. 1.9.2 adds the 15 letters that Fontspector, Google Fonts' font checker, found missing, each built from Inter's own parts in every member. They are the Cyrillic Ԑ ԑ, Ԓ ԓ, Ԝ ԝ, Ԥ ԥ, Ԩ ԩ, Ҟ ҟ and Ᲊ ᲊ, which Abkhazian, Chukot, Enets, Itelmen, Khanty, Orok and Northern Yukaghir need, and U+A7DD, the capital that Unicode 18 gives ɷ. ɷ and the six new lowercase pairs have small capitals. Inter's 24 zero-width combining marks in the private use area are now classed as marks, as Fontspector asks, where 1.9.1 classed them as letters. Every other glyph is 1.9.1's. 1.9.1 fixes three faults of 1.9. Every tabular class is one width again in every member at every weight: the tabular figures of Text and Serif had ranged over 27 units at Regular, with the 9 the widest in 1.9 and the 0 and 1 in 1.8, and each Italic's closing parenthesis was narrower than its other brackets. Katagami Mono's G is 1.8's again, without a spur, and cv10 sets the spur, where 1.9 had given it the spurred G of Sans. Katagami Serif's dotless superior and inferior i and j, which an accent takes, have their serifs back. A diff of every glyph against 1.8 also found changes that 1.9's notes did not name, and they stay. The small capitals, Roman numerals and circled forms built on I, l and G follow them, in Mono too, where the small capitals of I and ι now take the serif I. The single-storey a alternates and the turned П that Ц, Џ and Ҵ are built from take their letters' transforms, so Ц, Џ and Ҵ are as narrow as П in Text and Serif, and in Serif υ, ƙ, ɑ, ɒ, ɗ, ɋ and the single-storey a alternates take its serifs. Each Italic's small capitals moved by a unit, because the capital stem is now measured halfway up. The CJK companions are 1.9's with the new version number. 1.9 draws apart the characters an interface sets side by side. Katagami Sans, Round and Text draw the capital I with serifs and the l with a tail, Katagami Serif draws the l with a tail, Katagami Sans's G has a spur, and Text and Serif take Katagami's figures, whose 6, 9 and 3 read apart from b, q, g and 8. Each old form stays a character variant away (cv08, cv05, cv10, cv02 to cv04 and cv09), and the Disambiguation sets ss02 and ss04 keep the new forms, where they turned Katagami Mono's I and l back into plain ones. 1.9 also gives З, Ɛ, Ӡ and ʒ Inter's drawings back in Sans and Round, and sets the lowercase alternates of Text and Serif, and the letters built on them, at their x-height. Each 1.8 form that is now an alternate draws as it did in 1.8, point for point, because every transform now treats an alternate Inter gives a private-use code point as its base letter. Katagami Serif's Ц, Џ and Ҵ take serifs on their stems, ɑ, ɒ, ɗ and ɋ are cut as their base letters are, and the CJK companions carry the new Latin. 1.8 gives Katagami Serif's g one bowl, Text's g cut like every other letter, and moves the g with two bowls and its accented forms to the stylistic set ss09, named Two-bowl g, which CSS turns on with `font-feature-settings: "ss09"`. Every other font is 1.7's with the new version number. 1.7 sets Katagami Text and Katagami Serif at Inter's size, so their capitals stand at 1490 units as the other members' do. Through 1.6 every glyph of both was scaled by 0.96, which set them about 4 percent smaller than Sans, Round and Mono at the same font size. Their lowercase stays 0.71 of the capitals, and the line height is unchanged. Every other font is 1.6's with the new version number. 1.6 redraws the K of Katagami Serif. The top of its leg stays inside the thinned arm, where in 1.4 and 1.5 its corner showed as a spur on the arm at Regular and as a step under it at Bold and Black. The leg of K now stands on a foot serif with two wings, and the legs of k and of the small capitals, which stand close to their stems, take its outer wing. The small capitals of the letters Inter builds from another capital, such as κ, м, ν and α, now take their serifs as their Latin twins do, without the barbs and notches they showed at Bold and Black. Every other font is 1.5's with the new version number. 1.5 brings the tops of Katagami Serif's a, c and g closer to Geist Serif: a and c end in a block, a level cut about a stem wide that the stroke meets upright, and g's ear is a solid flag on the shoulder of its upper bowl. Every other font is 1.4's with the new version number. In 1.4 Katagami Serif is redrawn after Geist Serif: wedge serifs that taper to a fine tip and climb the stroke in a curved bracket, lowercase heads that slope about 20 degrees, pointed beaks on the arms of E, F, L, T and Z, thick and thin strokes as a broad pen draws them, curved ends that run past their cut to a beak, and a g with two bowls. Its horizontal strokes are 0.40 of the stem at Regular, where 1.3's were 0.49. The other four members and the CJK companions are 1.3's with the new version number. In 1.3 the four CJK companions are built from IBM Plex Sans TC, JP and KR and from Frex Sans GB in place of Noto Sans CJK, so their hanzi, kana and Hangul follow Plex's squared design, and each has its own Black. 1.3 also keeps the two fixes the 1.2 download gained on 12 November. Every member's Windows clipping box covers every glyph at every weight, where at Black 15 glyphs of each proportional member had fallen below it. Katagami Serif's dotted circle takes its dots from the stem before the serifs are cut, so its dots grow with the weight and its ring stands as tall as the x-height. In 1.2 Katagami Serif's small capitals became as heavy as its lowercase; in 1.1 they were heavier at every weight, and at 800 and 900 the counters of M, N, U and K filled in.

1.1 gave each Italic the 28 merged scripts and each CJK companion an Italic. Since 0.1 Katagami has gained an Italic for every member, a reworked Katagami Serif (serifs that hold at Thin, a lighter Black, crisper brackets, even spacing and small facets on its curved terminals), two hand corrections (a straight Q tail and a squarer 2), Greek and Cyrillic fitted to Katagami Mono's cell, nine more scripts, 93 characters Inter does not have, small capitals for 620 letters, accents that attach to Cyrillic and Greek letters, and corrected names, version numbers, STAT, gasp and prep tables, and Windows clipping metrics.

The fonts are not hinted yet. They carry the gasp and prep tables an unhinted font needs. The 28 merged scripts are Noto's design at Katagami's size and weight, and redrawing them in Katagami's style is design work for each script.

## Credits

Katagami starts from [Inter](https://github.com/rsms/inter) by Rasmus Andersson. Its merged scripts come from [Noto](https://github.com/notofonts), and its CJK companions from [IBM Plex Sans](https://github.com/IBM/plex) TC, JP and KR and [Frex Sans GB](https://gitee.com/NightFurySL2001/flex-sc), all under the SIL Open Font License. Camber (Eduardo Manso, Emtype Foundry) was measured for Katagami Sans's proportions and curves, Berkeley Mono (U.S. Graphics) for the mono cell, PP Mori (Pangram Pangram) for Katagami Text's proportions, PP Mori and Geist (Vercel) for Katagami Round, and NewsSerif (Henning Skibbe, Character Type) for the first serifs. Katagami Serif followed the design notes of Signifier (Kris Sowersby, Klim Type Foundry) through 1.3, and now takes its serifs, beaks, contrast and terminals from Geist Serif (Vercel, SIL OFL 1.1), measured from its release files. Katagami contains none of their outlines.

The name comes from katagami (型紙, "pattern paper"), the Japanese paper stencils cut to dye patterns on cloth.

## License

Katagami is licensed under the [SIL Open Font License 1.1](OFL.txt). It is a modified version of Inter and keeps the copyright notices of Inter and of Noto. The CJK companions are modified versions of IBM Plex Sans TC, JP and KR and of Frex Sans GB, and keep IBM's notice with its Reserved Font Name "Plex" and the Frex Sans authors' notice; no Katagami name uses "Plex". The build code in `tools/` is licensed under the [MIT License](tools/LICENSE).
