# Plan 002: The command bar's download and the download page take the version from the build's data

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md` of the fonts repository (`~/repos/Katagami`), unless a
> reviewer dispatched you and told you they maintain the index.
>
> **Drift check (run first)**: `git diff --stat fca0c77..HEAD -- public/site.js public/render.js download-page.html about-page.html app/layout.tsx lib/prerender.ts README.md`
> If any of these files changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P1
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none. If plan 007 has landed, `pnpm build` also runs its stamp check, which step 7 of this plan satisfies.
- **Category**: bug
- **Repository**: `Kevin-Liu-01/Katagami-Website` (private), local checkout `~/repos/Katagami-Website`. One step runs a tool from `Kevin-Liu-01/Katagami` (`~/repos/Katagami`) without changing that repository.
- **Planned at**: site commit `fca0c77`, fonts commit `b648dbb`, 2026-11-09

## Why this matters

The command bar that opens on every page with Cmd+K, Ctrl+K or "/" has an action labelled "Download Katagami 1.0". It opens `/download/Katagami-1.0.zip`, which returns 404 on the live site, because the site serves `Katagami-1.2.zip`. The version is typed by hand there and in nine more places, so each release needs hand edits that can be missed. After this plan the label, the address and the install steps come from `public/download/files.json`, which the fonts build writes beside the zip.

## Current state

The site is a Next.js 16 app whose pages are hand-written HTML fragments. `tools/build_site.py` in the fonts repository turns each fragment into a record in `content/pages/`, and the app renders the records.

- `public/download/files.json` is generated beside the zip. Its relevant fields at `fca0c77`: `{"version": "1.2", "zip": {"file": "Katagami-1.2.zip", "bytes": 59022523, "files": [...]}, "members": [...], "italics": [...], "cjk": [...]}`.
- `public/render.js` holds renderers that the build runs. `lib/prerender.ts` replaces every `<!-- render:NAME -->` marker in a page's body with the output of the renderer `NAME`, and hands `files.json` to the renderers as `window.KATAGAMI_FILES`. The replacement is a plain string replace, so a marker also works inside an attribute value.
- `download-page.html` and `about-page.html` are fragments. `public/site.js` is the script every page shares. `app/layout.tsx` writes the `<body>` tag.

`public/site.js:401` (the fault):

```js
    { label: "Download Katagami 1.0", words: "download zip install", run: () => go("/download/Katagami-1.0.zip") },
```

`public/site.js:393` defines `const go = (href) => { location.href = href; };`, and line 417 already reads `document.body.dataset.tables`.

`public/render.js:223` and `:235-239`:

```js
  const zipMeta = () => { const z = root.KATAGAMI_FILES.zip; return `${z.file}  ${size(z.bytes)}`; };
```

```js
  root.KatagamiRender = {
    specs, ladder, "ladder-fx": ladderFx, "curve-stage": curveStage, "curve-nums": curveNums,
    "glyph-chips": glyphChips, "glyph-facts": glyphFacts,
    features, "feature-facts": featureFacts, "feature-jump": featureJump, featureCards, featureGroups,
    files, "cjk-files": cjkFiles, "zip-meta": zipMeta, "map-stats": mapStats, "map-people": mapPeople,
  };
```

`download-page.html`, the seven lines that type the version:

```html
2:   <meta name="description" content="Download Katagami 1.2: five variable fonts and four CJK companions, each with an Italic, under the SIL Open Font License 1.1.">
75:  <div class="big">Katagami 1.2</div>
78:  <a class="get" id="zip" href="/download/Katagami-1.2.zip" download><svg ...
124: <li>Open <code>Katagami-1.2.zip</code>.</li>
130: <li>Open <code>Katagami-1.2.zip</code> and extract it.</li>
135: <li>Extract the zip with <code>unzip Katagami-1.2.zip</code>.</li>
136: <li>Copy the fonts with <code>mkdir -p ~/.local/share/fonts &amp;&amp; cp -r Katagami-1.2/*.ttf Katagami-1.2/cjk ~/.local/share/fonts/</code>.</li>
```

Line 2 is dead. `record()` in the fonts repository's `tools/build_site.py:955` removes a fragment's `<meta name="description">`, and the page's description comes from `PAGE_META` in that file, which already uses the build's version. Line 76 already uses a marker: `<div class="meta" id="zip-meta"><!-- render:zip-meta --></div>`. The page body lies between `<!-- site:nav -->` (line 66) and `<!-- site:footer -->` (line 154), and only the body is run through the markers. All of lines 75 to 136 are inside it.

`about-page.html:398` (inside that page's body, lines 235 to 409):

```html
      <p class="st-lead">Katagami 1.2 is out.</p>
```

`lib/prerender.ts:13-16`:

```ts
const PUBLIC = path.join(/* turbopackIgnore: true */ process.cwd(), "public");
const SCRIPTS = ["data.js", "hero.js", "render.js"].map((f) => path.join(/* turbopackIgnore: true */ PUBLIC, f));
// the download page's file list, which build_site.py writes beside the downloads, and the map's data
const FILES = path.join(/* turbopackIgnore: true */ PUBLIC, "download", "files.json");
```

`app/layout.tsx:54-55`:

```tsx
      {/* the glyph tables' stamped address, for the glyph wall and the command bar's search */}
      <body data-tables={`/glyphs.js?v=${stamps["glyphs.js"] ?? ""}`}>
```

`README.md:122` names `` `Katagami-1.2.zip` `` in its file table.

Left as they are on purpose: `about-page.html:361-363` are timeline entries that say what versions 1.0, 1.1 and 1.2 added. They are history, not the current version.

Conventions to match: the scripts in `public/` are plain JavaScript with two-space indentation, double quotes and `const` arrow functions. Comments are lower-case sentence fragments that say why. Copy rules for text a reader sees: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, no dashes, and no other typeface named. This plan changes no wording, only where the version comes from.

## Environment

- Work in a git worktree of `~/repos/Katagami-Website` on a new branch `advisor/002-download-action-and-version-from-data` cut from `origin/main`. If your harness has not put you in one, create it: `git -C ~/repos/Katagami-Website worktree add -b advisor/002-download-action-and-version-from-data ~/repos/Katagami-Website-advisor-002 origin/main`. Never edit the main checkouts at `~/repos/Katagami-Website` or `~/repos/Katagami`.
- Never read or commit `.env.local`.
- A fresh site worktree has no `node_modules`. Before `pnpm install`, run `df -h /System/Volumes/Data` and confirm at least 30 GB is free. If not, tell the operator and stop.
- `content/pages/`, `content/site.json` and most of `public/` are generated by the fonts repository's tools. Edit the fragment and regenerate. Never edit a record by hand.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours. Step 7 runs `tools/build_site.py --pages`, which only rewrites page records and takes under a minute.
- A site generator run without `KATAGAMI_SITE` set to the site worktree writes into a new folder beside the fonts checkout. Always set it.
- Do not start a dev server. Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Install | `pnpm install` | exit 0 |
| Syntax check | `node --check public/site.js && node --check public/render.js` | exit 0, no output |
| Run the renderers as the build does | the `node -e` command in step 1 | the line shown there |
| Regenerate records | the command in step 7 | exit 0, no output |
| Build and typecheck | `pnpm build` | exit 0 |

The site has no test, lint or typecheck script. `pnpm build` is its only existing check, and it type-checks.

## Scope

**In scope** (the only files you should modify):
- `public/render.js`
- `download-page.html`
- `about-page.html` (line 398 only)
- `lib/prerender.ts`
- `app/layout.tsx`
- `public/site.js` (line 401 only)
- `README.md` (line 122 only)
- `content/site.json` and `content/pages/{index,about,convert,download,faq,features,glyphs,map}.json`, rewritten by the generator in step 7, never by hand

**Out of scope** (do NOT touch, even though they look related):
- `public/download/files.json` and the zip. The fonts build writes them.
- `about-page.html:361-363`, the release timeline.
- `components/SiteFooter.tsx`. It already prints the version from `content/site.json`.
- Anything in the fonts repository. You run one of its tools and change none of its files.
- `public/*.md`, `public/llms*.txt`, the library records. `tools/build_seo.py` writes them from the build's version already.

## Git workflow

- Branch: `advisor/002-download-action-and-version-from-data`.
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`.
- One commit holding the hand edits and the regenerated records. Site commit messages are one declarative sentence that says what is now true, for example "Share previews play the hello film without the stray c". Use: `The command bar's download and the download page read the version from the downloads' own file list`.
- Stage by explicit path. Do NOT push or open a pull request.

## Steps

### Step 1: Add four renderers to `public/render.js`

Directly after the `zipMeta` line (line 223), add:

```js
  // the release the downloads hold: its version, the zip's name, the folder it unpacks to and its address
  const version = () => root.KATAGAMI_FILES.version;
  const zipName = () => root.KATAGAMI_FILES.zip.file;
  const zipDir = () => zipName().replace(/\.zip$/, "");
  const zipHref = () => `/download/${zipName()}`;
```

In the `root.KatagamiRender = { ... }` object, change the last line to:

```js
    files, "cjk-files": cjkFiles, "zip-meta": zipMeta, version, "zip-name": zipName, "zip-dir": zipDir, "zip-href": zipHref,
    "map-stats": mapStats, "map-people": mapPeople,
```

**Verify**: run this from the worktree root. It loads the scripts the way `lib/prerender.ts` does.

```bash
node -e 'const fs=require("fs"),vm=require("vm");const w={KATAGAMI_FILES:JSON.parse(fs.readFileSync("public/download/files.json","utf8")),KATAGAMI_MAP:JSON.parse(fs.readFileSync("public/map/map.json","utf8"))};const c=vm.createContext({window:w});for(const f of ["data.js","hero.js","render.js"])vm.runInContext(fs.readFileSync("public/"+f,"utf8"),c);const R=w.KatagamiRender;console.log(R["version"](),R["zip-name"](),R["zip-dir"](),R["zip-href"]())'
```

It prints `1.2 Katagami-1.2.zip Katagami-1.2 /download/Katagami-1.2.zip`. If the fonts have moved to a later version, the three values follow `jq -r '.version, .zip.file' public/download/files.json`.

### Step 2: Replace the typed version in `download-page.html`

Make these seven edits. Match on the text, because deleting line 2 shifts the later line numbers by one.

1. Delete the whole line that starts `<meta name="description" content="Download Katagami 1.2`.
2. `<div class="big">Katagami 1.2</div>` becomes `<div class="big">Katagami <!-- render:version --></div>`.
3. `href="/download/Katagami-1.2.zip"` becomes `href="<!-- render:zip-href -->"`. Change nothing else on that line.
4. `<li>Open <code>Katagami-1.2.zip</code>.</li>` becomes `<li>Open <code><!-- render:zip-name --></code>.</li>`.
5. `<li>Open <code>Katagami-1.2.zip</code> and extract it.</li>` becomes `<li>Open <code><!-- render:zip-name --></code> and extract it.</li>`.
6. `<code>unzip Katagami-1.2.zip</code>` becomes `<code>unzip <!-- render:zip-name --></code>`.
7. `cp -r Katagami-1.2/*.ttf Katagami-1.2/cjk ~/.local/share/fonts/` becomes `cp -r <!-- render:zip-dir -->/*.ttf <!-- render:zip-dir -->/cjk ~/.local/share/fonts/`.

**Verify**:
- `rg -n 'Katagami[- ]1\.[0-9]' download-page.html; echo "exit $?"` prints `exit 1`.
- `rg -o 'render:(version|zip-name|zip-dir|zip-href)' download-page.html | wc -l` prints `7`.
- `rg -c 'meta name="description"' download-page.html; echo "exit $?"` prints `exit 1`.

### Step 3: Replace the typed version in `about-page.html`

`<p class="st-lead">Katagami 1.2 is out.</p>` becomes `<p class="st-lead">Katagami <!-- render:version --> is out.</p>`.

**Verify**: `rg -c 'Katagami <!-- render:version --> is out\.' about-page.html` prints `1`.

### Step 4: Give the layout the release from `files.json`

In `lib/prerender.ts`, after the `const MAP = ...` line (line 17), add:

```ts
/** The release the downloads hold, from download/files.json: its version and the zip's address. */
export function release(): { version: string; zip: string } {
  const files = JSON.parse(fs.readFileSync(FILES, "utf8")) as { version: string; zip: { file: string } };
  return { version: files.version, zip: `/download/${files.zip.file}` };
}
```

In `app/layout.tsx`, add `import { release } from "@/lib/prerender";` beside the other imports. Inside `RootLayout`, after `const siteJs = ...`, add `const { version, zip } = release();`. Replace the comment and the `<body ...>` line with:

```tsx
      {/* the glyph tables' stamped address, for the glyph wall and the command bar's search, and the
          release the downloads hold, for the command bar's download */}
      <body data-tables={`/glyphs.js?v=${stamps["glyphs.js"] ?? ""}`} data-version={version} data-zip={zip}>
```

Read the file through the existing `FILES` constant only. It carries the `turbopackIgnore` comment that keeps the 119 MB `public/` folder out of the server bundle.

**Verify**: `rg -c 'data-version=\{version\} data-zip=\{zip\}' app/layout.tsx` prints `1`, and `rg -c 'export function release' lib/prerender.ts` prints `1`.

### Step 5: Fix the action in `public/site.js`

Replace line 401 with:

```js
    // the release comes from download/files.json through the body's data attributes (app/layout.tsx)
    { label: `Download Katagami ${document.body.dataset.version || ""}`.trim(), words: "download zip install", run: () => go(document.body.dataset.zip || "/download") },
```

**Verify**: `rg -n 'Katagami[- ]1\.[0-9]' public/site.js; echo "exit $?"` prints `exit 1`, and `node --check public/site.js` exits 0.

### Step 6: Update the README's file table

In `README.md` line 122, replace `` `Katagami-1.2.zip` `` with `` `Katagami-<version>.zip` ``. Change nothing else on the line.

**Verify**: `rg -c 'Katagami-<version>\.zip' README.md` prints `1`.

### Step 7: Regenerate the page records

The fragments and two stamped scripts changed, so the records in `content/pages/` and the stamps in `content/site.json` must be rewritten. Use an unmodified fonts checkout at its `origin/main`, so the footer's commit link stays a pushed commit. Run from the site worktree root:

```bash
git -C ~/repos/Katagami fetch origin --quiet && git -C ~/repos/Katagami worktree add --detach ~/repos/Katagami-advisor-002-fonts origin/main
```

```bash
KATAGAMI_SITE="$PWD" ~/repos/Katagami/.venv/bin/python -B ~/repos/Katagami-advisor-002-fonts/tools/build_site.py --pages
```

```bash
git -C ~/repos/Katagami worktree remove ~/repos/Katagami-advisor-002-fonts
```

The second command prints nothing and finishes in under a minute. At `fca0c77` the generator at `b648dbb` reproduces all eight committed records exactly from the unedited fragments, so every difference you see comes from your edits, the two new stamps and the build date.

**Verify**:
- `git status --short content/ | sort` lists exactly nine modified files: `content/site.json` and the eight records `content/pages/{about,convert,download,faq,features,glyphs,index,map}.json`. Every record changes because each carries the build date.
- The six records whose fragments you did not edit differ only in stamps and the date. This prints six lines that end in `same`:

```bash
for p in convert faq features glyphs index map; do a=$(git show "HEAD:content/pages/${p}.json" | jq -r '.head + .main + .tail' | sed -E 's/\?v=[0-9a-f]{10}//g' | shasum | cut -c1-12); b=$(jq -r '.head + .main + .tail' "content/pages/${p}.json" | sed -E 's/\?v=[0-9a-f]{10}//g' | shasum | cut -c1-12); echo "${p} $([ "${a}" = "${b}" ] && echo same || echo DIFFERENT)"; done
```
- `jq -r .commit content/site.json` equals `git -C ~/repos/Katagami rev-parse --short origin/main`.
- `jq -r .main content/pages/download.json | rg -o 'render:(version|zip-name|zip-dir|zip-href)' | wc -l` prints `7`.
- `jq -r '.stamps["site.js"]' content/site.json` equals `shasum -a 256 public/site.js | cut -c1-10`, and the same holds for `render.js`.
- `git status --short | rg -v '^ M (content/|public/render.js|public/site.js|download-page.html|about-page.html|lib/prerender.ts|app/layout.tsx|README.md)'; echo "exit $?"` prints `exit 1`. Nothing else changed.

### Step 8: Build and read the rendered page

Run `pnpm install`, then `pnpm build`.

**Verify**: with `Z=$(jq -r .zip.file public/download/files.json)` and `V=$(jq -r .version public/download/files.json)` set in the same command:

- `pnpm build` exits 0.
- `rg -q "href=\"/download/${Z}\"" .next/server/app/download.html && echo found` prints `found`.
- `rg -q "data-zip=\"/download/${Z}\"" .next/server/app/download.html && rg -q "data-version=\"${V}\"" .next/server/app/download.html && echo found` prints `found`.
- `rg -c '<!-- render:' .next/server/app/download.html .next/server/app/about.html; echo "exit $?"` prints `exit 1`. No marker reaches the page.
- `rg -q "unzip ${Z}" .next/server/app/download.html && rg -q "Katagami ${V} is out" .next/server/app/about.html && echo found` prints `found`.

### Step 9: Commit

Stage the eight hand-edited files and the nine regenerated files by explicit path, read `git diff --cached --stat`, and commit with the message in "Git workflow".

**Verify**: `git status --short` prints nothing.

## Test plan

- The site has no test framework. The checks are the `node -e` renderer run in step 1, the `rg` checks on the fragments and the scripts, and the checks on the built HTML in step 8.
- The regression this plan fixes is covered by step 5 (no typed version in `site.js`) and step 8 (`data-zip` on every page holds the zip that exists).
- Verification: `pnpm build` exits 0 and every check in step 8 holds.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `rg -n 'Katagami[- ]1\.[0-9]' public/site.js download-page.html` finds nothing (exit 1)
- [ ] `rg -n 'Katagami 1\.[0-9] is out' about-page.html` finds nothing (exit 1)
- [ ] The step 1 command prints the version, the zip's name, its folder and its address from `files.json`
- [ ] `pnpm build` exits 0
- [ ] `.next/server/app/download.html` holds `href="/download/<zip from files.json>"` and no `<!-- render:` marker
- [ ] `jq -r .commit content/site.json` is a commit on the fonts repository's `origin/main`
- [ ] No files outside the in-scope list are modified (`git diff --stat fca0c77..HEAD --name-only`)
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- The code at the locations in "Current state" does not match the excerpts.
- `public/download/files.json` has no `version` or no `zip.file` field.
- The step 7 generator prints a traceback, runs longer than five minutes, or changes any file outside `content/site.json` and the eight records. It must not create a folder named `Katagami-Website` beside the fonts checkout. If it does, `KATAGAMI_SITE` was not set. Delete only the folder that run created and report.
- The loop in step 7 prints `DIFFERENT` for any record. The committed records were not made by the generator you ran, and regenerating would overwrite someone's work.
- `~/repos/Katagami/.venv/bin/python` does not exist.
- `pnpm build` fails with `No renderer for <!-- render:...`. A marker name in a fragment does not match a key of `KatagamiRender`.
- `.next/server/app/download.html` does not exist after a successful build. Run `find .next/server/app -maxdepth 1 -name 'download*'` and report what it prints.
- A step's verification fails twice after a reasonable fix attempt.

## Maintenance notes

- A release now needs no edit in `site.js` or `download-page.html`. The About page's timeline (`about-page.html:361-363`) still takes one hand-written entry per release, which is intended.
- `data-version` and `data-zip` come from `public/download/files.json`, which only a full `tools/build_site.py` run rewrites. The footer's "Download v" label comes from `content/site.json`. During a release the two agree once the full build has run.
- The markers work in attributes because `lib/prerender.ts` replaces them by string. If that file ever parses HTML instead, the `href` marker in `download-page.html` needs another mechanism.
- A reviewer should open the command bar on the deployed preview, choose "Download Katagami 1.2" and confirm that the zip downloads.
- Deferred: the dead `<title>` lines at the top of each fragment are also discarded by the generator. They type no version, so this plan leaves them.
