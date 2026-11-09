# Plan 016: Eight small faults in the site's scripts are closed

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md` of the fonts repository (`~/repos/Katagami`), unless a
> reviewer dispatched you and told you they maintain the index.
>
> **Drift check for Part A (run first, in the site worktree)**: `git diff --stat fca0c77..HEAD -- components/globe/map-data.ts map-page.html public/glyph-wall.js public/site.js page.html faq-page.html convert-page.html`
> **Drift check for Part B (run first, in the fonts worktree)**: `git diff --stat b648dbb..HEAD -- tools/build_site.py`
> If any of these files changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P3
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none. Plans 002 and 007 edit other lines of `public/site.js`, `map-page.html` and `tools/build_site.py`. If they have landed, keep their lines.
- **Category**: bug
- **Repository**: Part A changes `Kevin-Liu-01/Katagami-Website` (private, `~/repos/Katagami-Website`). Part B changes `Kevin-Liu-01/Katagami` (public, `~/repos/Katagami`) and regenerates files in the site.
- **Planned at**: site commit `fca0c77`, fonts commit `b648dbb`, 2026-11-09

## Why this matters

Each fault here is small and rare, and each leaves a reader with a broken page and no message. A failed data request is read as map data. A failed script load leaves search on "Loading the glyph names" for the rest of the visit. An odd address fragment throws on the home page and the FAQ. Font-ify's fallback sample can fail and leave the progress bar running. The globe can show a different member from the one the reader saved. The FAQ's structured data, which search engines read, carries `&lt;link ...&gt;` in place of the code sample. This plan closes all eight, one step each.

## Current state

The site is a Next.js 16 app. `page.html`, `faq-page.html`, `convert-page.html` and `map-page.html` are hand-written page fragments with inline scripts. `tools/build_site.py` in the fonts repository turns each fragment into a record in `content/pages/`, and stamps `public/site.js` and `public/glyph-wall.js` with a content hash that browsers cache for a year. So after this plan's edits the records and stamps must be regenerated (step 10).

**Fault 1.** `components/globe/map-data.ts:45-50`, and the same pattern at lines 103, 116 and 121:

```ts
async function bytes(url: string): Promise<Uint8Array> {
  const buf = new Uint8Array(await (await fetch(url)).arrayBuffer());
  if (buf[0] !== 0x1f || buf[1] !== 0x8b) return buf; // a server may have unzipped it already
```

```ts
103:    p = Promise.all([bytes(`/map/grid-${res}.u16.gz${v}`), bytes(`/map/density-${res}.u8.gz${v}`), fetch(`/map/blends-${res}.json${v}`).then((r) => r.json() as Promise<number[][]>)])
116:    const json: MapJson = await (await fetch(url)).json();
121:      fetch(`/map/blends-1.json${v}`).then((r) => r.json() as Promise<number[][]>),
```

No response status is checked, so a 404 or 500 page is decoded as a grid. Every caller already handles a rejected promise: `MapGlobe.tsx:60` shows "The map data did not load.", `HomeScripts.tsx:66` and `letter-map.ts:530-535` ignore it, and lines 105 and 141 clear the cached promise.

**Fault 2.** `map-page.html:245-246`, `:735`, `:768` and `:792` repeat it for the flat map:

```js
245:  async function bytes(url) {
246:    const buf = new Uint8Array(await (await fetch(url)).arrayBuffer());
735:    const [g, d, b] = await Promise.all([bytes(`map/grid-${res}.u16.gz${v}`), bytes(`map/density-${res}.u8.gz${v}`), fetch(`map/blends-${res}.json${v}`).then((r) => r.json())]);
768:    D = await (await fetch(DATA_URL)).json();
792:    for (const r of ["0.5", "0.25"]) if (!levels[r]) loadLevel(r);
```

Line 798 already reports a thrown error: `boot().catch((err) => { $("#loading").textContent = `The map data did not load: ${err.message}`; });`. Line 792 starts two loads that nothing awaits, so a failure there is an unhandled rejection.

**Fault 3.** `public/glyph-wall.js:108-122`:

```js
  // glyphs.js, loaded once for every wall on the page; it fills window.KERF and announces itself
  let loading = null;
  function tables() {
    if (window.KERF && window.KERF.tables) return Promise.resolve();
    if (loading) return loading;
    loading = new Promise((resolve) => {
      document.addEventListener("katagami:tables", () => resolve(), { once: true });
      const s = document.createElement("script");
      s.src = (document.body && document.body.dataset.tables) || "/glyphs.js";
      s.async = true;
      s.onerror = () => { loading = null; };
      document.head.appendChild(s);
    });
    return loading;
  }
```

On a failed load the promise never settles. Its callers are `glyph-wall.js:548` (`tables().then(() => find(raw, commit))`), `:741` and `:745` (`tables().then(upgrade)`), and `site.js:414`. The wall's `note(text, miss)` at line 474 prints a message, and `true` marks it as a miss.

**Fault 4.** `public/site.js:404` and `:411-421`, and the message at `:460`:

```js
  let names = null, loadingNames = false, dialog = null, items = [], active = 0;
```

```js
    if (!loadingNames) {
      loadingNames = true;
      const done = () => { if (dialog?.open) render(); };
      if (window.KatagamiGlyphWall?.tables) window.KatagamiGlyphWall.tables().then(done);
      else {
        const s = document.createElement("script");
        s.src = document.body.dataset.tables || "/glyphs.js";
        s.onload = done;
        document.head.append(s);
      }
    }
```

```js
      : `<p class="cmdk-none">${q && !names ? "Loading the glyph names" : "Nothing matches"}</p>`;
```

`loadingNames` is never reset and the script has no `onerror`. `openBar()` resets the bar at line 498 with `input.value = ""; active = 0;`.

**Fault 5.** `page.html:1602`, in `route()`, which runs on load and on every `hashchange`:

```js
    const h = decodeURIComponent(location.hash.slice(1));
```

**Fault 6.** `faq-page.html:124`:

```js
  const open = (id) => { const q = document.getElementById(decodeURIComponent(id)); if (q?.matches("details.q")) q.open = true; };
```

A fragment such as `#99%` is not valid percent-encoding, and `decodeURIComponent` throws on it.

**Fault 7.** `convert-page.html:355-363`. `loadURL` calls it at line 347 when the opening demo cannot be fetched, after line 331 has shown a note with a running bar:

```js
  async function loadSample() {
    const mine = ++token;
    try {
      const html = await (await fetch("/fontify-sample.html")).text();
      if (mine !== token) return;
      state.source = { html, base: null, sheets: new Map(), bytes: html.length, linked: 0 };
      render(true);
    } catch {}
  }
```

`note(title, text, busy)` at line 315 replaces the note, and the bar runs only when `busy` is true. An existing failure note reads `note(`Could not convert ${new URL(url).host}`, `${e.message} Some sites refuse automated requests. Paste the page's HTML instead, or use the bookmarklet on the live site.`)`.

**Fault 8.** `map-page.html:774-777`, inside `boot()`:

```js
    if (FAMILY[saved] && D.stats[saved] && saved !== state.fam) {
      state.fam = saved;
      $("#fam").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.v === saved));
    }
```

Line 611 defines `const tell = (name, detail) => document.dispatchEvent(new CustomEvent(`katagami:map-${name}`, { detail }));`, and the click path at line 625 calls `tell("member", v)`. The globe (`components/globe/MapGlobe.tsx:53` and `:190`) reads the pressed button once when it mounts and then follows `katagami:map-member` events. `boot()` sends none, and `site.js:242-243` skips its own click when the button is already pressed. So a globe that mounted before the map data arrived keeps showing Katagami Round.

**Fault 9 (Part B).** `tools/build_site.py:985-991` in the fonts repository:

```python
def faq_entities(fragment: str) -> list:
    """The questions and answers of the FAQ page, as schema.org Question nodes."""
    out = []
    for m in re.finditer(r'<details class="q"[^>]*>.*?<h2>(.*?)</h2>.*?<div class="a">(.*?)</div>\s*</details>', fragment, re.S):
        answer = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip()
        out.append({"@type": "Question", "name": m.group(1), "acceptedAnswer": {"@type": "Answer", "text": answer}})
    return out
```

Tags are removed and character references are not decoded. `faq-page.html:53` holds `<pre class="copy-code">&lt;link rel="stylesheet" href="https://katagami.kevinliu.studio/fonts/katagami.css"&gt;</pre>`, so the answer to "How do I use Katagami on a website?" in `content/pages/faq.json` carries `&lt;link ...&gt;`. The file imports `hashlib`, `json`, `math`, `os`, `re` and others at lines 29-38, and not `html`. No variable in the file is named `html`. `app/[[...slug]]/page.tsx:61` escapes every `<` in the structured data as `<`, so a decoded `<link` is safe there.

Conventions to match. Site scripts: two-space indentation, double quotes, `const` arrow functions, comments as lower-case fragments that say why. Fonts: Python with long lines, double quotes, sentence docstrings, and `# noqa: E731` after a named lambda, as at `tools/build_site.py:1037`. Copy rules for the three messages a reader can see: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, no dashes, and no other typeface named. Use the exact wording given in the steps.

## Environment

- Work in a git worktree of each repository on a new branch cut from `origin/main`, and never edit the main checkouts at `~/repos/Katagami-Website` or `~/repos/Katagami`. If your harness has not put you in worktrees, create them:
  `git -C ~/repos/Katagami-Website worktree add -b advisor/016-small-site-script-faults ~/repos/Katagami-Website-advisor-016 origin/main`
  `git -C ~/repos/Katagami worktree add -b advisor/016-faq-entities ~/repos/Katagami-advisor-016 origin/main`
- Never read or commit `.env.local`.
- A fresh site worktree has no `node_modules`. Before `pnpm install`, run `df -h /System/Volumes/Data` and confirm at least 30 GB is free. If not, tell the operator and stop.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. Use the interpreter `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py`, fontmake or fontbakery. They take 15 minutes to over 3 hours. This plan runs only `tools/build_site.py --pages`, which rewrites page records and takes under a minute. Do not run `tools/build_seo.py`. It rewrites about 600 files with today's date.
- A site generator run without `KATAGAMI_SITE` set to the site worktree writes into a new folder beside the fonts checkout. Always set it.
- `content/pages/`, `content/site.json` and most of `public/` are generated. Never edit them by hand.
- Do not start a dev server. Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Install (site) | `pnpm install` | exit 0 |
| Syntax of the shared scripts | `node --check public/site.js && node --check public/glyph-wall.js` | exit 0, no output |
| Syntax of the fragments' inline scripts | the `node -e` command below | four lines ending in `inline scripts parse`, exit 0 |
| Regenerate records | the command in step 10 | exit 0, no output |
| Build and typecheck (site) | `pnpm build` | exit 0 |

The inline-script check, run from the site worktree root. On the unedited fragments it prints `page.html 4`, `faq-page.html 1`, `convert-page.html 1` and `map-page.html 1`, each followed by `inline scripts parse`.

```bash
node -e 'const fs=require("fs"),vm=require("vm");for(const f of process.argv.slice(1)){const html=fs.readFileSync(f,"utf8");let n=0;for(const m of html.matchAll(/<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g)){if(/type="(?!module|text\/javascript)/.test(m[1]))continue;n++;try{new vm.Script(m[2],{filename:f+" script "+n})}catch(e){console.log("SYNTAX ERROR in",f,"inline script",n,e.message);process.exitCode=1}}console.log(f,n,"inline scripts parse")}' page.html faq-page.html convert-page.html map-page.html
```

## Scope

**In scope** (the only files you should modify):
- Site: `components/globe/map-data.ts`, `map-page.html`, `public/glyph-wall.js`, `public/site.js`, `page.html`, `faq-page.html`, `convert-page.html`
- Fonts: `tools/build_site.py` (the `import html` line and `faq_entities` only)
- Site, rewritten by the generator in step 10 and never by hand: `content/site.json` and `content/pages/{index,about,convert,download,faq,features,glyphs,map}.json`

**Out of scope** (do NOT touch, even though they look related):
- `app/api/fetch/route.ts`, the relay. Plan 005 owns it.
- `components/globe/MapGlobe.tsx`. It already listens for the event step 8 sends.
- `public/faq.md` and `public/llms-full.txt`. `tools/build_seo.py` writes them from the same `faq_entities`, so they pick up Part B at the next release build. Do not run it here.
- Retry logic, new UI, or any change to wording beyond the three messages in the steps.

## Git workflow

- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. Stage by explicit path.
- Site commits are one declarative sentence that says what is now true, for example "Share previews play the hello film without the stray c". Use one commit for the site: `A failed map or glyph table load says so, an odd address fragment is read as typed, and the FAQ's structured data holds the code sample as written`.
- Fonts commits start with `Code:`, `Docs:` or `Fonts:`, for example "Code: the script merge compares the core's axis map with the merged font's at avar's precision". Use: `Code: the FAQ's structured data decodes character references, so a code sample reads as it does on the page`.
- Do NOT push or open a pull request.

## Part A: the site

### Step 1: Check the response status in `components/globe/map-data.ts`

Add this helper directly above `async function bytes` (line 45):

```ts
/** Fetches `url` and fails on an answer that is not a success, so an error page is never read as data. */
async function get(url: string): Promise<Response> {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url} answered ${response.status}`);
  return response;
}
```

Then replace `fetch(` with `get(` at the four other places: inside `bytes` (line 46), and at lines 103, 116 and 121. Change nothing else on those lines.

**Verify**: `rg -c '\bfetch\(' components/globe/map-data.ts` prints `1`, and `rg -c 'response\.ok' components/globe/map-data.ts` prints `1`.

### Step 2: Check the response status in `map-page.html`

1. Add this line directly above `async function bytes(url) {` (line 245):

```js
  // an answer that is not a success throws, so an error page is never read as data and boot() reports it
  const get = async (url) => { const r = await fetch(url); if (!r.ok) throw new Error(`${url} answered ${r.status}`); return r; };
```

2. Replace `fetch(` with `get(` on lines 246, 735 and 768. Change nothing else on those lines.
3. Change line 792 so a failed finer level is dropped instead of raising an unhandled rejection. The 1 degree level still draws:

```js
    for (const r of ["0.5", "0.25"]) if (!levels[r]) loadLevel(r).catch(() => {});
```

**Verify**: `rg -c '\bfetch\(' map-page.html` prints `1`, `rg -c 'loadLevel\(r\)\.catch' map-page.html` prints `1`, and the inline-script check prints `map-page.html 1 inline scripts parse`.

### Step 3: Settle `tables()` in `public/glyph-wall.js` when the script fails

1. In `tables()`, change `new Promise((resolve) => {` to `new Promise((resolve, reject) => {`, and replace the `s.onerror` line with:

```js
      // a failed load rejects, so a caller can say so, and the next call tries again
      s.onerror = () => { loading = null; s.remove(); reject(new Error("The glyph tables did not load.")); };
```

2. Line 548: `tables().then(() => find(raw, commit));` becomes `tables().then(() => find(raw, commit), () => note("The glyph names did not load.", true));`.
3. Lines 741 and 745: each `tables().then(upgrade)` becomes `tables().then(upgrade, () => {})`. The wall keeps the characters it already shows.

**Verify**:
- `rg -n 'tables\(\)' public/glyph-wall.js` shows exactly four lines: the definition and three calls, and each call has a second argument to `.then`.
- `rg -c 'reject\(new Error\("The glyph tables did not load\."\)\)' public/glyph-wall.js` prints `1`.
- `node --check public/glyph-wall.js` exits 0.

### Step 4: Settle the command bar's name loader in `public/site.js`

1. Line 404: add `namesFailed = false` to the declaration, so it reads `let names = null, loadingNames = false, namesFailed = false, dialog = null, items = [], active = 0;`.
2. Replace the block at lines 411-421 with:

```js
    if (!loadingNames && !namesFailed) {
      loadingNames = true;
      const done = () => { if (dialog?.open) render(); };
      // a failed load says so, and the bar tries again the next time it opens
      const failed = () => { loadingNames = false; namesFailed = true; if (dialog?.open) render(); };
      if (window.KatagamiGlyphWall?.tables) window.KatagamiGlyphWall.tables().then(done, failed);
      else {
        const s = document.createElement("script");
        s.src = document.body.dataset.tables || "/glyphs.js";
        s.onload = done;
        s.onerror = () => { s.remove(); failed(); };
        document.head.append(s);
      }
    }
```

3. Line 460: replace `"Loading the glyph names"` with `(namesFailed ? "The glyph names did not load" : "Loading the glyph names")`.
4. In `openBar()`, change `input.value = ""; active = 0;` to `input.value = ""; active = 0; namesFailed = false;`.

The `!namesFailed` guard matters. Without it the failed render would start the load again at once, in a loop.

**Verify**: `rg -c 'namesFailed' public/site.js` prints `5`, and `node --check public/site.js` exits 0.

### Step 5: Guard the hash in `page.html`

Replace line 1602 with:

```js
    // a hash that is not valid percent-encoding is read as typed
    let h = location.hash.slice(1);
    try { h = decodeURIComponent(h); } catch (e) { /* keep the raw hash */ }
```

**Verify**: `rg -c 'try \{ h = decodeURIComponent\(h\); \}' page.html` prints `1`, and the inline-script check prints `page.html 4 inline scripts parse`.

### Step 6: Guard the hash in `faq-page.html`

Replace line 124 with:

```js
  // a hash that is not valid percent-encoding is read as typed
  const open = (id) => { try { id = decodeURIComponent(id); } catch (e) { /* keep the raw hash */ } const q = document.getElementById(id); if (q?.matches("details.q")) q.open = true; };
```

**Verify**: `rg -c 'try \{ id = decodeURIComponent\(id\); \}' faq-page.html` prints `1`, and the inline-script check prints `faq-page.html 1 inline scripts parse`.

### Step 7: Report a failed sample in `convert-page.html`

Replace `loadSample` (lines 355-363) with:

```js
  async function loadSample() {
    const mine = ++token;
    try {
      const response = await fetch("/fontify-sample.html");
      if (!response.ok) throw new Error(`The sample page answered ${response.status}.`);
      const html = await response.text();
      if (mine !== token) return;
      state.source = { html, base: null, sheets: new Map(), bytes: html.length, linked: 0 };
      render(true);
    } catch (e) {
      // the note replaces the running bar that loadURL left
      if (mine === token) note("Could not load the sample page", "Type an address, or paste a page's HTML.");
    }
  }
```

**Verify**: `rg -c 'Could not load the sample page' convert-page.html` prints `1`, `rg -c '\} catch \{\}' convert-page.html` prints `1` where it printed `2` before (the one that remains guards `localStorage` near line 483), and the inline-script check prints `convert-page.html 1 inline scripts parse`.

### Step 8: Tell the globe the saved member in `map-page.html`

Inside the `if` at lines 774-777, add one line after the `aria-pressed` line:

```js
      // the globe view read the bar before this, so it is told, as a click tells it
      tell("member", saved);
```

**Verify**: `rg -c 'tell\("member", saved\)' map-page.html` prints `1`, and the inline-script check still prints `map-page.html 1 inline scripts parse`.

Do not commit the site yet. Step 10 regenerates its records first.

## Part B: the fonts repository, then the site's records

### Step 9: Decode character references in `faq_entities`

In the fonts worktree, in `tools/build_site.py`:

1. Add `import html` on its own line between `import hashlib` and `import json` (line 29-30).
2. Replace `faq_entities` (lines 985-991) with:

```python
def faq_entities(fragment: str) -> list:
    """The questions and answers of the FAQ page, as schema.org Question nodes. Tags are
    dropped and character references decoded, so a code sample reads as it does on the page."""
    text = lambda s: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()  # noqa: E731
    out = []
    for m in re.finditer(r'<details class="q"[^>]*>.*?<h2>(.*?)</h2>.*?<div class="a">(.*?)</div>\s*</details>', fragment, re.S):
        out.append({"@type": "Question", "name": text(m.group(1)), "acceptedAnswer": {"@type": "Answer", "text": text(m.group(2))}})
    return out
```

Do not commit yet. The generator writes the fonts checkout's `HEAD` into the site's footer, and `HEAD` must still be a pushed commit when it runs.

**Verify** (from the fonts worktree root, with the site worktree's absolute path in place of `<site>`):

```bash
KATAGAMI_SITE=<site> ~/repos/Katagami/.venv/bin/python -B -c 'import sys, re; sys.path.insert(0, "tools"); import build_site as b; q = b.faq_entities((b.SITE / "faq-page.html").read_text()); bad = [x for x in q if re.search(r"&(lt|gt|amp|quot|#\d+);", x["name"] + x["acceptedAnswer"]["text"])]; print(len(q), len(bad), any("<link rel=" in x["acceptedAnswer"]["text"] for x in q))'
```

It prints `11 0 True`. Before the change it prints `11 1 False`.

### Step 10: Regenerate the page records

From the fonts worktree root:

```bash
KATAGAMI_SITE=<site> ~/repos/Katagami/.venv/bin/python -B tools/build_site.py --pages
```

It prints nothing and finishes in under a minute. At the planned commits the generator reproduces all eight committed records exactly from the unedited fragments, so every difference comes from this plan's edits, the new stamps and the build date.

**Verify**, in the site worktree:
- `git status --short content/ | sort` lists exactly nine modified files: `content/site.json` and `content/pages/{about,convert,download,faq,features,glyphs,index,map}.json`.
- `jq -r '[.graph[] | select(.["@type"]=="FAQPage") | .mainEntity[]] | length' content/pages/faq.json` prints `11`.
- `jq -r '.graph[] | select(.["@type"]=="FAQPage") | .mainEntity[] | .name + " " + .acceptedAnswer.text' content/pages/faq.json | rg -c '&(lt|gt|amp|quot);'; echo "exit ${pipestatus[2]}"` prints `exit 1` (in bash use `${PIPESTATUS[1]}`), and the same pipe with `rg -c '<link rel="stylesheet"'` prints `1`.
- `jq -r '.stamps["site.js"]' content/site.json` equals `shasum -a 256 public/site.js | cut -c1-10`, and the same holds for `glyph-wall.js`.
- `jq -r .commit content/site.json` equals `git -C ~/repos/Katagami rev-parse --short origin/main`.
- The four records whose fragments you did not edit changed only in stamps and the date. This prints four lines that end in `same`:

```bash
for p in about download features glyphs; do a=$(git show "HEAD:content/pages/${p}.json" | jq -r '.head + .main + .tail' | sed -E 's/\?v=[0-9a-f]{10}//g' | shasum | cut -c1-12); b=$(jq -r '.head + .main + .tail' "content/pages/${p}.json" | sed -E 's/\?v=[0-9a-f]{10}//g' | shasum | cut -c1-12); echo "${p} $([ "${a}" = "${b}" ] && echo same || echo DIFFERENT)"; done
```

- `jq -r .tail content/pages/map.json | rg -c 'tell\("member", saved\)'` prints `1`. The edited fragment reached its record.

### Step 11: Build

In the site worktree run `pnpm install`, then `pnpm build`.

**Verify**: `pnpm build` exits 0, and `rg -q 'u003clink rel=' .next/server/app/faq.html && echo found` prints `found`. The structured data holds the decoded sample with its `<` escaped for the page.

### Step 12: Commit

In the fonts worktree, stage `tools/build_site.py` and commit with the fonts message. In the site worktree, stage the seven hand-edited files and the nine regenerated files by path, read `git diff --cached --stat`, and commit with the site message.

**Verify**: `git status --short` prints nothing in both worktrees.

## Test plan

- Neither repository has a test framework, and these faults live in browser scripts that no build step executes. The checks are the syntax checks, the `rg` checks per step, the Python check of `faq_entities` in step 9 (11 questions, none with a character reference, the sample decoded), and the record checks in step 10.
- The cases covered: an error response for map data (steps 1 and 2), a failed script load (steps 3 and 4), a malformed hash (steps 5 and 6), a failed sample (step 7), the saved member (step 8), and the FAQ sample (step 9).
- Verification: `pnpm build` exits 0 and every check in steps 9 to 11 holds.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `rg -c '\bfetch\(' components/globe/map-data.ts` prints `1` and `rg -c '\bfetch\(' map-page.html` prints `1`
- [ ] `node --check public/site.js` and `node --check public/glyph-wall.js` exit 0
- [ ] The inline-script check prints four `inline scripts parse` lines and no `SYNTAX ERROR`
- [ ] `rg -c 'decodeURIComponent' page.html` prints `1` and `rg -c 'decodeURIComponent' faq-page.html` prints `1`, each inside a `try`
- [ ] The step 9 command prints `11 0 True`
- [ ] No `&lt;` or `&gt;` in the FAQ entities of `content/pages/faq.json`
- [ ] `pnpm build` exits 0
- [ ] Fonts: `git diff --stat b648dbb..HEAD --name-only` lists only `tools/build_site.py`
- [ ] Site: `git diff --stat fca0c77..HEAD --name-only` lists only the in-scope site files
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- The code at the locations in "Current state" does not match the excerpts.
- `rg -n 'tables\(\)' public/glyph-wall.js public/site.js` shows a call site other than `glyph-wall.js:548`, `:741`, `:745` and `site.js:414`. An unhandled caller would turn a failed load into an unhandled rejection.
- The inline-script check prints `SYNTAX ERROR` after an edit and one fix attempt does not clear it.
- The step 10 generator prints a traceback, runs longer than five minutes, changes a file outside the nine listed, or creates a folder named `Katagami-Website` beside the fonts checkout. In the last case `KATAGAMI_SITE` was not set. Delete only the folder that run created and report.
- The loop in step 10 prints `DIFFERENT` for any record.
- Plan 007 has landed and `pnpm build` stops on a stamp problem after step 10. The regeneration did not run against this worktree.
- A step's verification fails twice after a reasonable fix attempt.

## Maintenance notes

- None of these paths has an automated test, because the site has no browser test harness. A reviewer should try three things on the preview: open `/faq#99%` and `/#99%` and confirm no error in the console, block `glyphs.js` in the browser's network panel and search a glyph name in the command bar, and save Katagami Mono as the member, reload `/map?view=globe` on a throttled connection and confirm the globe's paragraph names Katagami Mono.
- `public/faq.md` and `public/llms-full.txt` still carry `&lt;link ...&gt;` until `tools/build_seo.py` next runs. After that run the twin holds the sample as plain text inside the paragraph. Setting it as a fenced code block is deferred.
- `get` in `map-data.ts` and in `map-page.html` are two copies of one rule, as `bytes` already is in both files.
- A command bar that failed to load the names tries again each time it opens. If a later change keeps the bar open across navigations, revisit the `namesFailed` reset in `openBar()`.
