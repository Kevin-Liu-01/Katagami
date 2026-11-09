# Plan 007: A build stops on a stale stamp, and stamped map data and media are cached

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md` of the fonts repository (`~/repos/Katagami`), unless a
> reviewer dispatched you and told you they maintain the index.
>
> **Drift check for Part A (run first, in the site worktree)**: `git diff --stat fca0c77..HEAD -- next.config.ts package.json app/layout.tsx README.md`
> **Drift check for Part B (run first, in the fonts worktree)**: `git diff --stat b648dbb..HEAD -- tools/build_site.py`
> If any of these files changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P2
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none. Part B depends on Part A of this plan. If plan 003 (the Next.js upgrade) or plan 005 has edited `package.json`, keep their lines and add yours.
- **Category**: bug, perf
- **Repository**: Part A changes `Kevin-Liu-01/Katagami-Website` (private, `~/repos/Katagami-Website`). Part B changes `Kevin-Liu-01/Katagami` (public, `~/repos/Katagami`) and regenerates files in the site.
- **Planned at**: site commit `fca0c77`, fonts commit `b648dbb`, 2026-11-09

## Why this matters

Every shared script and stylesheet is requested as `/site.js?v=<hash>`, and the site tells browsers to keep any such address for a year without asking again. The hashes are written into `content/` by a tool in another repository, and nothing checks them. Four commits on the site's main branch changed a script or stylesheet by hand and shipped it under its old hash, so returning readers kept the old file against new markup. Part A makes the build fail when a hash does not match its file. It also gives the map's data and the films a cache lifetime, which they lack today. Part B stamps one more script that pages load unstamped.

## Current state

- `content/site.json` holds `stamps`, a map from a path under `public/` to the first 10 hex characters of the file's SHA-256. `tools/build_site.py` in the fonts repository writes it, and writes the same stamps into the page records in `content/pages/**/*.json` as `"/path?v=<stamp>"`.
- `app/layout.tsx:40-55` and `app/[[...slug]]/page.tsx:75` read six stamps by name: `site.js`, `site.css`, `glyphs.js`, `fonts/first.js`, `fonts/names.js` and `map/map.json`. A missing one falls back to an empty string, for example `` `/site.js?v=${stamps["site.js"] ?? ""}` ``.
- `public/fonts/katagami.css` names each font file as `url("KatagamiSans.woff2?v=3acb987635")`.
- `next.config.ts` sets the cache headers. `package.json` has no check.

`next.config.ts:10-22`:

```ts
    const day = "public, max-age=86400, stale-while-revalidate=604800";
    const hour = "public, max-age=3600, stale-while-revalidate=86400";
    return [
      { source: "/fonts/:path*", headers: [{ key: "Cache-Control", value: day }, { key: "Access-Control-Allow-Origin", value: "*" }] },
      { source: "/og/:path*", headers: [{ key: "Cache-Control", value: day }] },
      { source: "/data.js", headers: [{ key: "Cache-Control", value: hour }] },
      { source: "/:file(.+\\.md)", headers: [{ key: "Content-Type", value: "text/markdown; charset=utf-8" }, { key: "X-Robots-Tag", value: "noindex, follow" }, { key: "Cache-Control", value: hour }] },
      ...["/llms.txt", "/llms-full.txt"].map((source) => ({ source, headers: [{ key: "Content-Type", value: "text/plain; charset=utf-8" }, { key: "Cache-Control", value: "public, max-age=3600" }] })),
      { source: "/((?!fonts/|og/|map/|download/|api/).*)", headers: [{ key: "Vary", value: "Accept" }] },
      // a stylesheet, script or font URL stamped with its content hash never changes, so the
      // next page reuses it without asking the server again
      { source: "/:file(.+\\.(?:css|js|woff2))", has: [{ type: "query", key: "v" }], headers: [{ key: "Cache-Control", value: "public, max-age=31536000, immutable" }] },
    ];
```

When two rules set the same header, the later rule wins.

`package.json:6-10`:

```json
  "scripts": {
    "dev": "next dev -p 3078",
    "build": "next build",
    "start": "next start -p 3078"
  },
```

`README.md:146-148` (steps 3 to 5 of "Working on it") invite edits to stamped files and name the regeneration only for fragments:

```
3. Edit a fragment, `public/site.css`, `public/site.js` or a component. Components reload on save.
4. After editing a fragment, run `.venv/bin/python tools/build_site.py --pages` in the Katagami repository to rewrite the page records. Run it without the flag after the fonts change. It also writes the web fonts, `data.js` and the downloads.
5. Run `pnpm build` to check the production build.
```

Evidence, checked on 2026-11-09:

- Stale stamps on the site's main branch. `61032c0`: `site.js` stamped `43b5c6afdb`, file hash `f16f320ae9`. `99d73f6`: `site.css` stamped `ab45c9b735`, file hash `4bf424c86e`. `23eb741`: `site.js` stamped `340d899fd7` with hash `2195c94fa3`, and `site.css` stamped `ab45c9b735` with hash `1fb6a53255`. `6aa54a6`: `render.js` stamped `9475346bc7`, file hash `bb94e80aad`. At `fca0c77` every stamp matches.
- Live headers. `/site.js?v=df93ce25bc` returns `public, max-age=31536000, immutable`. `/site.js?v=` with an empty value returns the same, so a missing stamp is cached for a year too. `/map/map.json`, `/map/grid-1.u16.gz`, `/films/about.mp4`, `/stills/*`, `/katagami-paper.js` and `/download/Katagami-1.2.zip` all return `public, max-age=0, must-revalidate`.
- The map's grids are requested as `/map/grid-1.u16.gz?v=<version>`, `/map/density-1.u8.gz?v=<version>` and `/map/blends-1.json?v=<version>` (`components/globe/map-data.ts:102-121`, `map-page.html:734-735`). The version is `version` in `public/map/map.json`, which `tools/build_map.py:204` computes as a content hash of the grids. So these addresses change when the data does.
- Films, stills and paper images are referenced without a stamp, for example `src="/films/about.mp4"`. They must not be marked immutable.

Part B, in the fonts repository. `tools/build_site.py:839-843`:

```python
def asset_stamps() -> dict:
    assets = ["data.js", "glyphs.js", "hero.js", "render.js", "fontify.js", "katagami-apply.js", *(f"fonts/{name}" for name in FIRST), "site.css", "site.js", "library.css", "glyph-wall.js", "glyph-wall.css", "map/map.json", "download/files.json",
              "fonts/katagami.css", *(f"fonts/{name}" for name in (*WOFF2.values(), *WOFF2_ITALIC.values()))]
    return {rel: hashlib.sha256((PUBLIC / rel).read_bytes()).hexdigest()[:10] for rel in assets if (PUBLIC / rel).exists()}
```

`tools/build_site.py:956-957`, inside `record()`, is what stamps a fragment's addresses. It rewrites every quoted path that is a key of that dictionary:

```python
    for rel, digest in stamps.items():
        page = page.replace(f'"{rel}"', f'"/{rel}?v={digest}"').replace(f'"/{rel}"', f'"/{rel}?v={digest}"')
```

`katagami-paper.js` (65,696 bytes) is not in the list. The site's `page.html:793` and `about-page.html:411` load it as `<script src="/katagami-paper.js" defer></script>`, so it is the one shared script served without a stamp. Adding its name to the list is all that is needed.

Conventions to match. Site: TypeScript and `.mjs` with two-space indentation and double quotes, comments as sentences that say why. Fonts: Python with long lines, double quotes, docstrings as sentences. Copy rules for the README text: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, no dashes.

## Environment

- Work in a git worktree of each repository on a new branch cut from `origin/main`, and never edit the main checkouts at `~/repos/Katagami-Website` or `~/repos/Katagami`. If your harness has not put you in worktrees, create them:
  `git -C ~/repos/Katagami-Website worktree add -b advisor/007-stamp-check-and-cache-headers ~/repos/Katagami-Website-advisor-007 origin/main`
  `git -C ~/repos/Katagami worktree add -b advisor/007-stamp-katagami-paper ~/repos/Katagami-advisor-007 origin/main`
- Never read or commit `.env.local`.
- A fresh site worktree has no `node_modules`. Before `pnpm install`, run `df -h /System/Volumes/Data` and confirm at least 30 GB is free. If not, tell the operator and stop.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. Use the interpreter `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours. This plan runs only `tools/build_site.py --pages`, which rewrites page records and takes under a minute.
- A site generator run without `KATAGAMI_SITE` set to the site worktree writes into a new folder beside the fonts checkout. Always set it.
- `content/pages/`, `content/site.json` and most of `public/` are generated. Never edit them by hand.
- Step 4 starts a local server. Stop it by its recorded PID in the same command. Never use `pkill` or `killall`. Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Install (site) | `pnpm install` | exit 0 |
| Stamp check | `pnpm check:stamps` | exit 0, `N stamps match their files.` |
| List the header rules | the `node --input-type=module -e` command in step 3 | one line per rule |
| Build (site) | `pnpm build` | exit 0, and the stamp line appears first |
| Regenerate records | the command in step 7 | exit 0, no output |

## Scope

**In scope** (the only files you should modify):
- Site: `scripts/check-stamps.mjs` (create), `package.json` (the `scripts` block only), `next.config.ts`, `README.md` (steps 4 and 5 of "Working on it")
- Fonts: `tools/build_site.py` (the `assets` list in `asset_stamps()` only)
- Site, rewritten by the generator in step 7 and never by hand: `content/site.json` and `content/pages/{index,about,convert,download,faq,features,glyphs,map}.json`

**Out of scope** (do NOT touch, even though they look related):
- `app/layout.tsx` and `app/[[...slug]]/page.tsx`. Their `?? ""` fallbacks stay. The check makes them unreachable in a build that passes.
- The `has` condition of the stamped rule. Do not add a `value` pattern to it. Whether Vercel reads that value as a pattern could not be confirmed, and a wrong guess would remove the year-long caching from every asset.
- `tools/build_seo.py` and the library records. Do not run it. It rewrites about 600 files with today's date.
- Any film, still or paper file, and their addresses in the fragments.

## Git workflow

- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. Stage by explicit path.
- Site commits are one declarative sentence that says what is now true, for example "Share previews play the hello film without the stray c". Use two: `The build stops when a stamp in content does not match its file, and stamped map data and the films are cached` for Part A, and `The stencil paper script's address carries its content hash` for the regenerated records of Part B.
- Fonts commits start with `Code:`, `Docs:` or `Fonts:`, for example "Code: the script merge compares the core's axis map with the merged font's at avar's precision". Use: `Code: the site build stamps katagami-paper.js, so its address changes when the file does`.
- Do NOT push or open a pull request.

## Part A: the site

### Step 1: Add `scripts/check-stamps.mjs`

Create the folder `scripts/` if it does not exist, and this file. It was run against `fca0c77`: it printed `960 stamps match their files.`, and it failed correctly when a file was changed, a stamp was emptied or a required stamp was removed.

```js
// Checks every content-hash stamp against the file it names. tools/build_site.py in the
// Katagami repository writes the stamps, and next.config.ts caches a stamped address for a
// year, so a file that changed under an old stamp would never reach a returning reader.
// `pnpm check:stamps` runs this, and so does every `pnpm build`.
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const PUBLIC = path.join(ROOT, "public");
// the stamps app/layout.tsx and app/[[...slug]]/page.tsx read by name
const REQUIRED = ["site.js", "site.css", "glyphs.js", "fonts/first.js", "fonts/names.js", "map/map.json"];

const hashes = new Map();
function hashOf(rel) {
  if (!hashes.has(rel)) {
    const file = path.join(PUBLIC, rel);
    hashes.set(rel, existsSync(file) ? createHash("sha256").update(readFileSync(file)).digest("hex").slice(0, 10) : null);
  }
  return hashes.get(rel);
}

// each problem once, with the first place it was seen and how many places have it
const problems = new Map();
let checked = 0;
function fail(text, where) {
  const seen = problems.get(text);
  if (seen) seen.count++;
  else problems.set(text, { where, count: 1 });
}
function check(rel, stamp, where) {
  checked++;
  const real = hashOf(rel);
  if (real === null) fail(`public/${rel} is stamped and does not exist`, where);
  else if (stamp !== real) fail(`${rel} is stamped ${stamp || "(empty)"} and the file hashes to ${real}`, where);
}

const site = JSON.parse(readFileSync(path.join(ROOT, "content", "site.json"), "utf8"));
const stamps = site.stamps ?? {};
for (const rel of REQUIRED) if (!stamps[rel]) fail(`no stamp for ${rel}, which the layout or a page asks for by name`, "content/site.json");
for (const [rel, stamp] of Object.entries(stamps)) check(rel, stamp, "content/site.json");

// every "/path?v=stamp" a page record carries in its head, body or tail
const stamped = /"\/([^"?#]+)\?v=([0-9a-f]*)"/g;
function walk(dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(file);
    else if (entry.name.endsWith(".json")) {
      const record = JSON.parse(readFileSync(file, "utf8"));
      const where = path.relative(ROOT, file);
      for (const part of [record.head, record.main, record.tail]) {
        for (const [, rel, stamp] of String(part ?? "").matchAll(stamped)) check(rel, stamp, where);
      }
    }
  }
}
walk(path.join(ROOT, "content", "pages"));

// every font file the web stylesheet names
const sheet = path.join(PUBLIC, "fonts", "katagami.css");
for (const [, name, stamp] of readFileSync(sheet, "utf8").matchAll(/url\("([^"?]+)\?v=([0-9a-f]*)"\)/g)) check(`fonts/${name}`, stamp, "public/fonts/katagami.css");

if (problems.size) {
  console.error(`${problems.size} stamp problem${problems.size === 1 ? "" : "s"}:`);
  for (const [text, { where, count }] of problems) console.error(`  ${text} (${where}${count > 1 ? ` and ${count - 1} more` : ""})`);
  console.error("Run tools/build_site.py --pages in the Katagami repository with KATAGAMI_SITE set to this checkout, then commit content/.");
  process.exit(1);
}
console.log(`${checked} stamps match their files.`);
```

**Verify**: `node scripts/check-stamps.mjs; echo "exit $?"` prints a line of the form `960 stamps match their files.` and `exit 0`. The number can differ if the site has moved on.

### Step 2: Run the check before every build

Change the `scripts` block of `package.json` to:

```json
  "scripts": {
    "dev": "next dev -p 3078",
    "prebuild": "node scripts/check-stamps.mjs",
    "build": "next build",
    "start": "next start -p 3078",
    "check:stamps": "node scripts/check-stamps.mjs"
  },
```

pnpm runs `prebuild` before `build` by default. If another plan has already added scripts, keep them and add these two.

**Verify**:
- `pnpm check:stamps; echo "exit $?"` prints the stamps line and `exit 0`.
- The check catches a hand edit. Run `printf '\n' >> public/site.js; pnpm check:stamps; echo "exit $?"; git restore public/site.js`. It prints `1 stamp problem:`, a line that starts `site.js is stamped`, and `exit 1`.
- After the restore, `pnpm check:stamps` exits 0 again and `git status --short public/site.js` prints nothing.

### Step 3: Cache stamped map data and the media in `next.config.ts`

Insert four rules after the `Vary` rule and before the comment above the stamped rule, and widen the stamped rule to `.json` and `.gz`. The end of the array becomes:

```ts
      { source: "/((?!fonts/|og/|map/|download/|api/).*)", headers: [{ key: "Vary", value: "Accept" }] },
      // films, stills and paper images keep their names when they are recut, so a day, not a year
      ...["/films/:path*", "/stills/:path*", "/paper/:path*"].map((source) => ({ source, headers: [{ key: "Cache-Control", value: day }] })),
      // the zip is rebuilt under its name within a version, and files.json is read by tools
      { source: "/download/:path*", headers: [{ key: "Cache-Control", value: hour }] },
      // a stylesheet, script, font or data URL stamped with its content hash never changes, so the
      // next page reuses it without asking the server again. The map's grids carry map.json's version.
      { source: "/:file(.+\\.(?:css|js|woff2|json|gz))", has: [{ type: "query", key: "v" }], headers: [{ key: "Cache-Control", value: "public, max-age=31536000, immutable" }] },
    ];
```

**Verify**: this lists the rules without a build.

```bash
node --input-type=module -e 'const c=(await import(process.cwd()+"/next.config.ts")).default; for (const r of await c.headers()) console.log(r.source, "|", r.has ? JSON.stringify(r.has) : "-", "|", r.headers.map((h)=>h.key+": "+h.value).join("; "))'
```

It prints 12 lines. The last five are, in order, `/films/:path*`, `/stills/:path*`, `/paper/:path*` each with `Cache-Control: public, max-age=86400, stale-while-revalidate=604800`, then `/download/:path*` with `Cache-Control: public, max-age=3600, stale-while-revalidate=86400`, then `/:file(.+\.(?:css|js|woff2|json|gz)) | [{"type":"query","key":"v"}] | Cache-Control: public, max-age=31536000, immutable`.

### Step 4: Build, then read the headers from a local server

Run `pnpm install`. Then build once and keep the log outside the repository:

```bash
pnpm build > "${TMPDIR:-/tmp}/katagami-007-build.log" 2>&1; echo "exit $?"; rg -c 'stamps match their files' "${TMPDIR:-/tmp}/katagami-007-build.log"; rm "${TMPDIR:-/tmp}/katagami-007-build.log"
```

**Verify**: it prints `exit 0` and then `1`. If it prints `exit 0` and no count, pnpm did not run `prebuild`. That is a STOP condition.

Then run this as ONE command, so the server is stopped by its own PID:

```bash
node node_modules/next/dist/bin/next start -p 3099 >/dev/null 2>&1 & SERVER_PID=$!; S=$(jq -r '.stamps["site.js"]' content/site.json); M=$(jq -r '.stamps["map/map.json"]' content/site.json); G=$(jq -r .version public/map/map.json); curl -s -o /dev/null --retry 20 --retry-connrefused --retry-delay 1 http://localhost:3099/robots.txt; for u in "/fonts/katagami.css" "/site.js?v=${S}" "/map/map.json?v=${M}" "/map/grid-1.u16.gz?v=${G}" "/map/blends-1.json?v=${G}" "/map/map.json" "/films/about.mp4" "/stills/fontify-before.webp" "/paper/patch-1600.webp" "/download/files.json"; do printf '%s  ' "${u}"; curl -sI "http://localhost:3099${u}" | /usr/bin/grep -i '^cache-control' | tr -d '\r'; echo; done; kill "${SERVER_PID}"
```

**Verify**, line by line:
- `/fonts/katagami.css` shows `max-age=86400, stale-while-revalidate=604800`. This rule existed before the plan. It is the control: if this line does not show that value, the local server does not apply header rules to files in `public/`. In that case skip the rest of this verification, say so in your report, and continue. Step 3's listing still stands.
- The four addresses with `?v=` show `public, max-age=31536000, immutable`.
- `/map/map.json` without a stamp does not show `immutable`.
- `/films/about.mp4`, `/stills/fontify-before.webp` and `/paper/patch-1600.webp` show `max-age=86400, stale-while-revalidate=604800`.
- `/download/files.json` shows `max-age=3600, stale-while-revalidate=86400`.
- `lsof -i :3099; echo "exit $?"` prints `exit 1`. Nothing is left listening.

### Step 5: Say in the README when to regenerate

In `README.md`, replace steps 4 and 5 of "Working on it" (lines 147-148) with:

```
4. After editing a fragment or a stamped file in `public/`, such as `site.css`, `site.js` or `render.js`, run `.venv/bin/python tools/build_site.py --pages` in the Katagami repository to rewrite the page records and the stamps. Run it without the flag after the fonts change. It also writes the web fonts, `data.js` and the downloads.
5. Run `pnpm build` to check the production build. It stops when a stamp in `content/` does not match its file, and `pnpm check:stamps` runs that check alone.
```

**Verify**: `rg -c 'pnpm check:stamps' README.md` prints `1`.

### Step 6: Commit Part A

Stage `scripts/check-stamps.mjs`, `package.json`, `next.config.ts` and `README.md` by path, read `git diff --cached --stat`, and commit with the Part A message.

**Verify**: `git status --short` prints nothing.

## Part B: the fonts repository, then the site's records

### Step 7: Stamp `katagami-paper.js` and regenerate

In the fonts worktree, in `tools/build_site.py`, add `"katagami-paper.js"` to the `assets` list in `asset_stamps()`, directly after `"katagami-apply.js"`. Change nothing else. Do not commit yet. The generator writes the fonts checkout's `HEAD` into the site's footer, and `HEAD` must still be a pushed commit when it runs.

**Verify** (from the fonts worktree root, with the site worktree's absolute path in place of `<site>`): `KATAGAMI_SITE=<site> ~/repos/Katagami/.venv/bin/python -B -c 'import sys; sys.path.insert(0, "tools"); import build_site as b; print("katagami-paper.js" in b.asset_stamps())'` prints `True`.

Then regenerate the records, from the fonts worktree root:

```bash
KATAGAMI_SITE=<site> ~/repos/Katagami/.venv/bin/python -B tools/build_site.py --pages
```

It prints nothing and finishes in under a minute. At the planned commits the generator reproduces all eight committed records exactly from the fragments, so every difference comes from the new stamp and the build date.

**Verify**, in the site worktree:
- `git status --short | sort` lists exactly nine modified files: `content/site.json` and `content/pages/{about,convert,download,faq,features,glyphs,index,map}.json`.
- `jq -r '.stamps["katagami-paper.js"]' content/site.json` equals `shasum -a 256 public/katagami-paper.js | cut -c1-10`.
- `jq -r .tail content/pages/about.json | rg -c 'katagami-paper\.js\?v=[0-9a-f]{10}'` prints `1`, and `jq -r .main content/pages/index.json | rg -c 'katagami-paper\.js\?v=[0-9a-f]{10}'` prints `1`.
- `jq -r .commit content/site.json` equals `git -C ~/repos/Katagami rev-parse --short origin/main`.
- Apart from stamps, no record changed. This prints eight lines that end in `same`:

```bash
for p in about convert download faq features glyphs index map; do a=$(git show "HEAD:content/pages/${p}.json" | jq -r '.head + .main + .tail' | sed -E 's/\?v=[0-9a-f]{10}//g' | shasum | cut -c1-12); b=$(jq -r '.head + .main + .tail' "content/pages/${p}.json" | sed -E 's/\?v=[0-9a-f]{10}//g' | shasum | cut -c1-12); echo "${p} $([ "${a}" = "${b}" ] && echo same || echo DIFFERENT)"; done
```

- `pnpm check:stamps` exits 0 and its count is 3 higher than in step 1.

### Step 8: Commit Part B

In the fonts worktree, stage `tools/build_site.py` and commit with the fonts message. In the site worktree, stage the nine regenerated files by path and commit with the second site message.

**Verify**: `git status --short` prints nothing in both worktrees, and `git -C <fonts worktree> show --stat --format=%s HEAD` lists only `tools/build_site.py` with one changed line.

## Test plan

- Neither repository has a test framework. `scripts/check-stamps.mjs` is itself the regression test for the four stale-stamp commits. Step 2 exercises its failing path, and steps 1 and 7 its passing path.
- The header rules are checked twice: as data in step 3 and as served headers in step 4.
- Verification: `pnpm build` exits 0 with the stamp line, and every check in steps 4 and 7 holds.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] Site: `pnpm check:stamps` exits 0
- [ ] Site: after `printf '\n' >> public/site.js`, `pnpm check:stamps` exits 1, and after `git restore public/site.js` it exits 0
- [ ] Site: `pnpm build` exits 0 and prints a `stamps match their files` line
- [ ] Site: the step 3 command lists the five new or changed rules
- [ ] Site: `jq -r '.stamps["katagami-paper.js"]' content/site.json` is the hash of `public/katagami-paper.js`
- [ ] Fonts: `git diff --stat b648dbb..HEAD --name-only` lists only `tools/build_site.py`
- [ ] Site: `git diff --stat fca0c77..HEAD --name-only` lists only the in-scope site files
- [ ] No process is listening on port 3099
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- The code at the locations in "Current state" does not match the excerpts.
- Step 1 reports a stamp problem on an unmodified checkout. The site already holds a stale stamp, and the owner needs to know before anything else changes.
- `pnpm build` does not print the stamp line. The pre-script did not run.
- The step 7 generator prints a traceback, runs longer than five minutes, changes a file outside the nine listed, or creates a folder named `Katagami-Website` beside the fonts checkout. In the last case `KATAGAMI_SITE` was not set. Delete only the folder that run created and report.
- The loop in step 7 prints `DIFFERENT` for any record.
- `kill "${SERVER_PID}"` fails or port 3099 is still in use. Report the PID. Do not use `pkill` or `killall`.
- A step's verification fails twice after a reasonable fix attempt.

## Maintenance notes

- Vercel builds with the repository's `build` script, so the pre-script should run there. A reviewer should confirm that the first deployment's build log shows the `stamps match their files` line. If the project's Build Command was overridden to `next build` in Vercel's settings, the check does not run there.
- After the first deployment, the operator should read the live headers with the `curl -sI` loop from step 4 against the preview address. The step 4 server is Next's own. Vercel applies the same rules through its own router.
- An address with an empty `v` is still cached for a year on the live site. The check makes an empty stamp fail the build. Narrowing the rule with `value: "[0-9a-f]{10}"` is deferred until someone confirms on a preview deployment that Vercel reads the value as a pattern.
- A film, still or paper image that is recut under the same name can show its old version for up to a day. If that matters for a release, stamp those addresses in `tools/build_site.py` the way step 7 stamps the script.
- Any new file that a page loads with a `?v=` must be added to `asset_stamps()` in the fonts repository, and any new stamp the app reads by name must be added to `REQUIRED` in `scripts/check-stamps.mjs`.
- Plan 006 adds a `check` script. `check:stamps` belongs in it.
