# Plan 014: Both repositories tell an agent the rules, and a release has a written order

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in the `plans/README.md` beside this file, unless a reviewer dispatched
> you and told you they maintain the index.
>
> This plan has two parts. Part A changes the fonts repository and Part B
> changes the site repository. Each part stands alone and has its own drift
> check and done criteria.
>
> **Drift check for Part A (run first, in the fonts worktree)**:
> `git diff --stat b648dbb..HEAD -- tools/build.sh tools/build_site.py tools/build_seo.py tools/build_map.py tools/build_world.py tools/kerf_build/fontops.py tools/qa.sh README.md AGENTS.md RELEASE.md CLAUDE.md`
> **Drift check for Part B (run first, in the site worktree)**:
> `git diff --stat fca0c77..HEAD -- README.md package.json next.config.ts AGENTS.md CLAUDE.md`
> A changed file does not stop this plan by itself. Steps A1 and B1 recheck
> every fact the new documents state. If one of those checks fails, treat it
> as a STOP condition.

## Status

- **Priority**: P3
- **Effort**: S
- **Risk**: LOW (documents only)
- **Depends on**: none. The documents mention the check commands of plans 006 and 007 as "if present", so they are true before and after those plans.
- **Category**: dx
- **Repository**: Part A changes `Kevin-Liu-01/Katagami` (public), local checkout at `~/repos/Katagami`. Part B changes `Kevin-Liu-01/Katagami-Website` (private), local checkout at `~/repos/Katagami-Website`.
- **Planned at**: fonts commit `b648dbb` and site commit `fca0c77`, 2026-11-09

## Why this matters

Agents do most of the work on Katagami, and neither repository has an `AGENTS.md` or a `CLAUDE.md`. Each session has to rediscover that a build takes hours, that the site tools write into the wrong folder from a git worktree, which files are generated, and which design questions are closed. A release is about twenty steps across two repositories and is written down nowhere, and the 1.1 and 1.2 releases both missed one of them: the command bar still downloads `Katagami-1.0.zip`. Three short documents fix that.

## Current state

- Neither repository has `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING` or a release document. `README.md` in each describes what exists. `SPEC.md` in the fonts repository records design numbers.
- The facts the new documents state were read from the code on 2026-11-09. Steps A1 and B1 check each one again with a command.
  - The site path: `tools/build_site.py:55` reads `KATAGAMI_SITE` and falls back to `ROOT.parent / "Katagami-Website"`. `tools/build_map.py:38` and `tools/logo.py:29` do the same, `tools/build_seo.py:26` imports the path from `build_site`, and `tools/og.mjs`, `tools/readme.mjs` and `tools/stills.mjs` each read the same variable. From a worktree at `.claude/worktrees/<name>/` the fallback folder does not exist.
  - Build times: `README.md:151` says a proportional member takes 15 to 40 minutes. The owner has measured a full Serif build at over 3 hours and a full `tools/build_site.py` run at almost 3 hours on a busy machine.
  - Fast loops: `tools/serif_lab/lablib.py:1-3` ("No font build: a sheet takes a few seconds"), `tools/serif_lab/prep.py:1-6`, `tools/proof.py:1-9`, `tools/build_world.py:4` (`--only`), and `tools/build_site.py:1153-1157` (`--pages`, `--data`, `--first`).
  - The version lives in one place, `tools/kerf_build/fontops.py:23`: `VERSION = (1, 200)`. `tools/finish.py:108` and `tools/build_cjk.py:125` write it into the files.
  - The footer's commit: `tools/build_site.py:718-721` takes `git rev-parse --short HEAD` of the fonts checkout that runs the tool, and the site links it to GitHub.
  - Asset hashes: `tools/build_site.py:839-842` hashes a fixed list of files under the site's `public/`, and `write_pages` (`:994-1008`) writes the hashes into `content/site.json`. The site's `next.config.ts:21` gives any `.css`, `.js` or `.woff2` address with a `v` query a one-year immutable cache.
- The order of a release, read from the last releases:
  - Fonts 1.2 was three commits made within two minutes: `2b22a51` "Code: version 1.200, and the site prints it as 1.2" (one line in `fontops.py`), `0fae3a0` "Fonts: Katagami 1.2, whose ..." (all 18 font files, though only Serif's two changed size), and `b648dbb` "Docs: the README and SPEC for version 1.2, whose ..." (`README.md` and `SPEC.md`).
  - The tag `v1.2` points at `b648dbb`, the Docs commit. The GitHub release `v1.2` carries one asset, `Katagami-1.2.zip`, 59,022,523 bytes, the same size as the site's `public/download/Katagami-1.2.zip`.
  - Site 1.2 was one commit, `fca0c77` "Katagami 1.2, whose ...", with 606 files. Its hand-edited files were `download-page.html`, `about-page.html` and `README.md`. Site 1.1 (`8df6e1b`) also hand-edited `faq-page.html`. Neither touched `public/site.js:401`, which still reads `Download Katagami 1.0`.
- The owner's rulings that the documents record. They are decisions, not open questions:
  - Each Italic glyph is its roman slanted.
  - Katagami Serif is the design approved on 27 October 2026.
  - The g keeps its tail, and Katagami Text keeps its double-storey a.
  - The t has no flat top.
  - Any glyph change needs the owner's approval on a proof before it ships.
  - The 28 merged scripts stay Noto's design for now.
  - Internal names keep the old project name "kerf", as in `kerf_build` and `window.KERF`.
  - The site has no borders or hairlines, and accents are solid blocks only.
  - The site names no other typeface except on /about and the library pages.
  - Site copy is complete declarative sentences.
- The owner's copy rules bind the three documents themselves, because people read them: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, and no dashes. The texts below already follow them. Do not reword them.

### Environment rules for both repositories

- Work in a git worktree on branch `advisor/014-agents-md` in each repository you change. If your harness already placed you in a worktree, use it. Otherwise run `git -C ~/repos/Katagami worktree add -b advisor/014-agents-md ~/repos/Katagami/.claude/worktrees/advisor-014-agents-md origin/main` for Part A, and the same command with `~/repos/Katagami-Website` in both places for Part B.
- Never edit the main checkouts at `~/repos/Katagami` and `~/repos/Katagami-Website`. Never read or commit `.env.local`.
- This plan runs no build, no install and no server. Never run `tools/build.sh`, a `tools/build_*.py`, fontmake or fontbakery here.
- Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| No dash in a document | `dashes FILE`, defined below | `0` |
| No semicolon in a document | `grep -c ';' FILE` | `0` |
| Scope | `git status --porcelain` | only the new files |

Define `dashes` once in your shell. It counts the lines that hold an em dash or an en dash, and it names the two characters by their bytes so that this plan holds neither.

```bash
dashes() { grep -c -E $'\xe2\x80\x94|\xe2\x80\x93' "$@"; }
```

This plan adds documents and has no test or build to run.

## Suggested executor toolkit

- If a skill named `agent-docs` is available, you may read it for the owner's layout conventions. Keep every fact and rule in the texts below. Do not let a skill replace them with a template.

## Scope

**In scope** (the only files you should modify):
- Part A: `AGENTS.md` (create), `RELEASE.md` (create), `CLAUDE.md` (create), all in the fonts repository root
- Part B: `AGENTS.md` (create), `CLAUDE.md` (create), both in the site repository root

**Out of scope** (do NOT touch, even though they look related):
- `README.md` and `SPEC.md` in either repository. Plan 012 corrects them.
- Any tool or source file. If a fact check fails, the document is wrong for today's code. Report it. Do not change code to match the document.
- `public/site.js:401` in the site. Plan 002 fixes the stale download action. The release document only tells the next release to check it.
- `.github/` and any workflow file.

## Git workflow

- Branch: `advisor/014-agents-md` in each repository.
- One commit per part. Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`.
- Fonts commit messages start with `Code:`, `Docs:` or `Fonts:`. Use: `Docs: AGENTS.md states the rules for agents, and RELEASE.md lists the steps of a release in order`
- Site commit messages are one declarative sentence that says what is now true. Use: `AGENTS.md states which files are generated, how to regenerate them and the rules for pages and copy`
- Stage by explicit path. Read `git diff --cached --stat` before each commit.
- Do NOT push or open a pull request unless the operator instructed it.

## Steps

## Part A: the fonts repository

### Step A1: Check the facts the documents state

Run each command in the fonts worktree. Every one must print at least one line.

```bash
grep -n 'KATAGAMI_SITE' tools/build_site.py tools/build_map.py tools/logo.py tools/og.mjs tools/readme.mjs tools/stills.mjs
grep -n '^VERSION = ' tools/kerf_build/fontops.py
grep -n -E '"--pages"|"--data"|"--first"' tools/build_site.py
grep -n -- '--only' tools/build_world.py
grep -n 'rev-parse' tools/build_site.py
grep -n '15 to 40 minutes' README.md
grep -n 'Run after tools/build_site.py and tools/build_map.py' tools/build_seo.py
grep -n 'Run after tools/build_seo.py' tools/og.mjs
grep -n 'GT_WORLD' tools/build_map.py
grep -n 'build/qa' tools/qa.sh
ls tools/serif_lab/prep.py tools/serif_lab/sheets.py tools/proof.py tools/finish.py tools/build_cjk.py
```

**Verify**: no command prints an empty result or an error. The first prints matches in all six files.
**Verify**: `ls AGENTS.md RELEASE.md CLAUDE.md 2>&1 | grep -c 'No such file'` → `3`

### Step A2: Create `AGENTS.md`

Create `AGENTS.md` in the repository root with exactly this content.

````markdown
# Katagami for agents

Read this file before you change anything here. README.md says what Katagami is and how it is built. SPEC.md records every design decision with its numbers. This file holds the rules that neither of them states. RELEASE.md lists the steps of a release in order.

## Two repositories

This repository holds the fonts in `fonts/` and the build tools in `tools/`. The website lives in a second repository, Katagami-Website, which is private. The tools here write most of that site. They write its web fonts, its data, its page records, its library pages and its download.

Set `KATAGAMI_SITE` to the absolute path of the site checkout or worktree you mean to write into. Without it the tools look for a folder named `Katagami-Website` beside this one, and from a git worktree that folder does not exist. `tools/build_site.py`, `tools/build_map.py`, `tools/build_seo.py`, `tools/logo.py`, `tools/og.mjs`, `tools/readme.mjs` and `tools/stills.mjs` all read it.

```bash
KATAGAMI_SITE=/absolute/path/to/Katagami-Website .venv/bin/python tools/build_site.py --pages
```

## What takes long

- `tools/build.sh` builds every member. One proportional member takes 15 to 40 minutes, and a full Katagami Serif build has taken over 3 hours on a busy machine.
- A full `tools/build_site.py` run has taken almost 3 hours on a busy machine.
- Never start either one to look at a single glyph or to check a small change. Use a fast loop, and ask the owner before a full build.

## Fast loops

- `.venv/bin/python -B tools/check.py` checks the committed fonts against README.md and SPEC.md in about twenty seconds, if that file is present.
- `tools/serif_lab/prep.py roman` pickles Katagami Serif's masters once, in a minute or two. `tools/serif_lab/sheets.py` then draws proof sheets of Serif's terminals in a few seconds each, with no font build. Both need `build/ufo`, which `tools/build.sh` makes on its first run.
- `tools/proof.py sans` draws a comparison sheet of a built member into `build/proofs/`. It also takes `mono`, `family`, `round`, `text` and `detail`.
- `tools/build_world.py serif --only Devanagari,Thai` merges only the scripts you name into a member that fontmake has already built.
- `tools/build_site.py --pages` rewrites only the site's page records and `content/site.json`. `--data` writes only `data.js` and `glyphs.js` and needs the masters in `build/`. `--first` writes only the first-paint font scripts.
- fontTools reads any committed font in a second or two. Use it to answer a question about a file in `fonts/` without building.

## Worktrees

A fresh worktree has no `.venv`, no `build/` and no `vendor/`, because git ignores all three. To read fonts or run a check there, use the main checkout's interpreter with `-B`, for example `~/repos/Katagami/.venv/bin/python -B tools/check.py`. The `-B` flag keeps Python from writing `__pycache__` folders. A build needs its own `.venv`, `vendor/` and `build/`, so run a build in the checkout that has them.

## Settled design

These decisions are made. Do not reopen them, and do not report them as faults.

- Each Italic glyph is its roman slanted. The family has no separate italic letterforms.
- Katagami Serif is the design the owner approved on 27 October 2026.
- The g keeps its tail, and Katagami Text keeps its double-storey a.
- The t has no flat top.
- The 28 merged scripts are Noto's design for now. Redrawing them is known future work.
- Internal names keep the old project name, as in `kerf_build` and `window.KERF`.

Any change to a glyph needs the owner's approval on a proof before it ships. Draw the proof, show it and wait. Proofs go to `build/proofs/`, which git ignores, and they are never committed. A change to a number in SPEC.md is a design change and follows the same rule.

## Commits

- A commit message starts with `Code:`, `Fonts:` or `Docs:` and then says what is now true in one sentence. An example is "Code: the script merge compares the core's axis map with the merged font's at avar's precision".
- Code, built fonts and documents go in separate commits.
- SPEC.md changes in the same series as the code whose numbers it records.
- Do not push, tag or publish without the owner's word.
````

**Verify**: `dashes AGENTS.md` → `0`
**Verify**: `grep -c ';' AGENTS.md` → `0`
**Verify**: `grep -c '^## ' AGENTS.md` → `6`

### Step A3: Create `RELEASE.md`

Create `RELEASE.md` in the repository root with exactly this content.

````markdown
# Releasing Katagami

A release changes two repositories. This list gives the steps in the order the 1.1 and 1.2 releases took them. Ask the owner before any push, tag or publish. The examples use 1.3 as the new version and 1.2 as the old one.

## In this repository

1. Get the owner's approval on a proof for every glyph that changes.
2. Set `VERSION` in `tools/kerf_build/fontops.py`. Version 1.3 is `(1, 300)`. Commit it alone, with a message such as "Code: version 1.300, and the site prints it as 1.3".
3. Build the members whose outlines changed with `tools/build.sh <member>`. Every file carries the version, so the other files are rewritten too. `tools/finish.py <member>` writes the version into a member's two files, and `tools/build_cjk.py` writes it into the CJK files. In 1.2 only Serif's outlines changed, and all 18 files were committed.
4. Run `tools/qa.sh all` and `tools/qa.sh cjk`. They need fontbakery, which `requirements.txt` does not list. The reports land in `build/qa/`. SPEC.md records the result of each run, and version 1.1 had no FAIL and no ERROR.
5. If `tools/check.py` is present, update its table to the new counts and run it.
6. Commit the fonts with a message such as "Fonts: Katagami 1.3, whose Italics do this or that".
7. Update README.md and SPEC.md. The README's Status section names the version and says what it added. SPEC's Coverage heading names the version, and its Quality checks section records the fontbakery run. Commit them with a message such as "Docs: the README and SPEC for version 1.3, whose Italics do this or that".
8. Push after the owner agrees. The site's footer links to the commit the site was built from, so that commit must be on GitHub before the site is.

## In the site repository

9. Work from a checkout of this repository whose HEAD is the pushed release commit. Set `KATAGAMI_SITE` to the site checkout.
10. Run `tools/build_site.py`. It writes the web fonts, `data.js`, `glyphs.js`, the first-paint scripts, the download zip, `files.json`, the page records and `content/site.json`, and it removes the old version's zip. It can take hours.
11. Run `tools/build_map.py` when the fonts' coverage changed. It needs the map data folder that `GT_WORLD` names.
12. Run `tools/build_seo.py`. It writes the library records, the Markdown twins, `llms.txt`, `llms-full.txt`, the sitemap and `build/og.json`.
13. Run `node tools/og.mjs` for the share cards. It needs playwright-core and Chrome. Set `KATAGAMI_PLAYWRIGHT` and `CHROME` when the paths in the script do not exist on the machine.
14. Edit by hand what no tool writes. Search the site for the old version first.

```bash
grep -n '1\.2' download-page.html about-page.html faq-page.html README.md public/site.js
```

   The download page names the version and links the zip. The About page takes a new timeline entry and a new status sentence. The site's README names the zip. The command bar's Download action in `public/site.js` names the version and the zip, and the 1.1 and 1.2 releases both missed it.
15. Run `tools/build_site.py --pages` again. It reads the edited fragments and rewrites `content/site.json`, so every hash there matches the final files.
16. In the site, run `pnpm check` if that script is present, then `pnpm build`. Open the home page, /download and /about on the local server.
17. When a picture's subject changed, serve the built site and redraw it. `node tools/stills.mjs` draws the stills. `BASE=http://localhost:3078 node tools/readme.mjs` and then `python3 tools/readme_shrink.py` draw the README images of both repositories.
18. Commit the site in one commit, with a message such as "Katagami 1.3, whose Italics do this or that".
19. Push the site after the owner agrees. Vercel deploys every push to `main`.

## After both are pushed

20. Tag the Docs commit of step 7 as `v1.3` and push the tag.
21. Create the GitHub release for the tag. Its notes say what changed. Attach `Katagami-1.3.zip` from the site's `public/download/`.
22. Check the live site. `/download/Katagami-1.3.zip` answers 200. The footer shows the new version, and its commit link opens. The command bar's Download action fetches the new zip.
````

**Verify**: `dashes RELEASE.md` → `0`
**Verify**: `grep -c ';' RELEASE.md` → `0`
**Verify**: `grep -c -E '^[0-9]+\. ' RELEASE.md` → `22`

### Step A4: Create `CLAUDE.md`

Claude Code loads `CLAUDE.md` at the start of a session and follows an `@path` import in it. Create `CLAUDE.md` in the repository root with exactly this one line, so Claude Code loads `AGENTS.md`:

```markdown
@AGENTS.md
```

**Verify**: `cat CLAUDE.md` → `@AGENTS.md`
**Verify**: `git status --porcelain` → exactly `?? AGENTS.md`, `?? CLAUDE.md` and `?? RELEASE.md`

Commit: `git add AGENTS.md RELEASE.md CLAUDE.md`, then the fonts message from "Git workflow".

## Part B: the site repository

### Step B1: Check the facts the document states

Run each command in the site worktree. Every one must print at least one line.

```bash
grep -n '"dev": "next dev -p 3078"' package.json
grep -n 'has: \[{ type: "query", key: "v" }\]' next.config.ts
grep -n 'generated faces' public/katagami-apply.js
grep -n 'tools/build_site.py --pages' README.md
grep -n 'Vercel deploys every push' README.md
ls page.html about-page.html convert-page.html download-page.html faq-page.html features-page.html glyphs-page.html map-page.html
ls public/site.css public/site.js public/glyph-wall.js public/glyph-wall.css public/hero.js public/render.js public/fontify.js public/katagami-paper.js public/katagami-apply.js public/fontify-sample.html
```

**Verify**: no command prints an empty result or an error.
**Verify**: `ls AGENTS.md CLAUDE.md 2>&1 | grep -c 'No such file'` → `2`

### Step B2: Create `AGENTS.md`

Create `AGENTS.md` in the repository root with exactly this content.

````markdown
# Katagami website for agents

Read this file before you change anything here. README.md describes every page and every file.

## What is hand-written and what is generated

- The pages are the fragments `page.html` and the seven `*-page.html` files. Edit those.
- `app/`, `components/`, `lib/`, `proxy.ts` and `next.config.ts` are hand-written.
- The hand-written files in `public/` are `site.css`, `site.js`, `glyph-wall.js`, `glyph-wall.css`, `hero.js`, `render.js`, `fontify.js`, `katagami-paper.js`, `fontify-sample.html` and `katagami-apply.js` outside its generated faces block.
- Everything under `content/` and everything else under `public/` is written by tools in the Katagami fonts repository. The README's Files table names the tool for each. Never edit a generated file. Edit the fragment or the tool, and run the tool again.

## Regenerating

The tools live in the fonts repository and write into this one. Run them from a fonts checkout whose HEAD is pushed, because the footer links to that commit. Set `KATAGAMI_SITE` to the absolute path of this checkout or worktree. Without it the tools look for a folder named `Katagami-Website` beside the fonts checkout, and from a git worktree that folder does not exist.

```bash
KATAGAMI_SITE=/absolute/path/to/this/checkout .venv/bin/python tools/build_site.py --pages
```

- Run `--pages` after you edit a fragment. It rewrites the page records in `content/pages/` and `content/site.json`.
- Run `--pages` after you edit any hand-written file under `public/` as well. Pages load those files with a `?v=` hash from `content/site.json`, and a browser keeps a hashed file for a year. A file that changes while its hash stays the same never reaches a returning reader.
- Never run `tools/build_site.py` without a flag to check a small change. The full run rebuilds every web font and has taken almost 3 hours.

## Checking

- `pnpm dev` serves the site at http://localhost:3078.
- `pnpm check` runs the quick checks, if that script is present.
- `pnpm build` is the full check. Run it before you commit.
- Stop every server you start.

## Rules for pages

These decisions are made. Do not reopen them, and do not report them as faults.

- The site has no borders and no hairlines.
- Accents are solid blocks only.
- The site names no other typeface except on /about and the library pages.
- Copy is complete declarative sentences. A sentence has no colon, semicolon or aside in its middle, and the copy has no dashes.
- Internal names keep the old project name, as in `window.KERF`.
- Any change to a glyph belongs to the fonts repository and needs the owner's approval on a proof.

## Commits and deploys

- A commit message is one declarative sentence that says what is now true. An example is "Share previews play the hello film without the stray c".
- Commit a fragment and its regenerated records together.
- Vercel deploys every push to `main`, so do not push without the owner's word.
- Never read or commit `.env.local`.
````

**Verify**: `dashes AGENTS.md` → `0`
**Verify**: `grep -c '^## ' AGENTS.md` → `5`
**Verify**: `grep -n ';' AGENTS.md` → no output

### Step B3: Create `CLAUDE.md`

Create `CLAUDE.md` in the repository root with exactly this one line:

```markdown
@AGENTS.md
```

**Verify**: `cat CLAUDE.md` → `@AGENTS.md`
**Verify**: `git status --porcelain` → exactly `?? AGENTS.md` and `?? CLAUDE.md`

Commit: `git add AGENTS.md CLAUDE.md`, then the site message from "Git workflow".

## Test plan

Documents have no tests. The fact checks in Steps A1 and B1 are the test of their content, and the `grep` checks after each step are the test of their form. A reviewer reads the three texts once against the code.

## Done criteria

Machine-checkable. ALL must hold for the part you did.

Part A:
- [ ] `AGENTS.md`, `RELEASE.md` and `CLAUDE.md` exist in the fonts repository root
- [ ] `dashes AGENTS.md RELEASE.md` prints `0` for both files
- [ ] `grep -c -E '^[0-9]+\. ' RELEASE.md` prints `22`
- [ ] `git show --stat HEAD` lists those three files and no other

Part B:
- [ ] `AGENTS.md` and `CLAUDE.md` exist in the site repository root
- [ ] `dashes AGENTS.md` prints `0`
- [ ] `git show --stat HEAD` lists those two files and no other

Both:
- [ ] `git status --porcelain` prints nothing
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- A fact check in Step A1 or B1 prints nothing or fails. Name the command. The document would then state something the code no longer does.
- `AGENTS.md`, `CLAUDE.md` or `RELEASE.md` already exists in the repository. Another plan or session wrote one, and merging two is a decision for the owner.
- You think a rule in the texts is wrong. The rules are the owner's rulings. Report the doubt and write the text as given.
- A step would need a change to code or to `README.md`.

## Maintenance notes

- These documents state facts about tools. When a plan changes a tool's behaviour, it updates the matching sentence in the same change. Plan 002 removes the hand edits to the download page and the command bar from step 14 of `RELEASE.md`. Plan 006 makes the words "if that file is present" and "if that script is present" unnecessary. Plan 007 changes what the stamp rule in the site's `AGENTS.md` should say if hashes become checked at build time. Plan 008 changes what happens when `KATAGAMI_SITE` is wrong, and the sentence here stays true either way. Plan 011 may add fontbakery to a requirements file, which changes step 4.
- `CLAUDE.md` is one import line on purpose. Rules go in `AGENTS.md`, which other agents read too.
- The fonts repository is public. Keep `AGENTS.md` and `RELEASE.md` free of anything the owner would not publish. The texts above name only what the public README and code already show.
- A reviewer should check the release order against the next real release and correct the list where practice differs.
