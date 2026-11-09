# Plan 018: The release zip is served from the GitHub release, and the site repository stops growing by 59 MB a release

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Step 0 is a decision that only Kevin can make. Do not start step 1 without his answer.**
>
> **Drift check (run first)**
> Part A, in the fonts worktree: `git diff --stat b648dbb..HEAD -- tools/build_site.py README.md`
> Part B, in the site worktree: `git diff --stat fca0c77..HEAD -- next.config.ts .gitignore README.md public/download`
> Plan 013 changes `tools/build_site.py` before this plan runs, so expect its diff there. For every other in-scope file, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P3
- **Effort**: M
- **Risk**: MED
- **Depends on**: plans/013-footer-commit-and-tagged-file-links.md, which adds the `--downloads` flag this plan runs. Kevin's answer to step 0.
- **Category**: perf
- **Repository**: Part A changes `Kevin-Liu-01/Katagami` at `~/repos/Katagami` (the generator and one README row). Part B changes `Kevin-Liu-01/Katagami-Website` at `~/repos/Katagami-Website` (a redirect, the zip's removal and regenerated output).
- **Planned at**: fonts commit `b648dbb`, site commit `fca0c77`, 2026-11-09

## Why this matters

The site repository's pack is 627 MB after 174 commits, and 542 MB of it is the history of `public/download` and `public/fonts`. Every release commits a new 59 MB zip, so every clone, worktree and deploy checkout gets slower. The same zip is already an asset of the fonts repository's GitHub release: `v1.2` carries `Katagami-1.2.zip` at 59,022,523 bytes, which is the size of the file in the site. If the site redirects `/download/Katagami-<version>.zip` to that asset, the address readers and page records use stays the same, and the site repository never takes another zip. The 542 MB already in history stays. Removing it means rewriting history, which is a separate decision.

## Current state

Part A paths are relative to the fonts repository root. Part B paths are relative to the site repository root.

- `tools/build_site.py` `write_downloads()` writes the zip into the site and removes older zips there (lines 1018 to 1023), then records it in `files.json` (lines 1047 and 1048):

```python
    out = PUBLIC / "download"
    out.mkdir(exist_ok=True)
    for old in out.glob("Katagami-*.zip"):
        if old.name != ZIP:
            old.unlink()
    zpath = out / ZIP
```

```python
    (out / "files.json").write_text(json.dumps({"version": VERSION, "zip": {"file": zpath.name, "bytes": zpath.stat().st_size, "files": listing},
                                                "members": files, "italics": italics, "cjk": cjk}, separators=(",", ":")))
```

  The zip is written with fixed timestamps, and the comment on line 1030 says "the same fonts make the same zip". It is rewritten only when a font file is newer than it.
- `tools/build_site.py` `site_facts()` reads the zip's size from the file in the site (lines 704 to 706). The footer prints it beside "Download v1.2":

```python
    zip_path = PUBLIC / "download" / ZIP
    if zip_path.exists():
        facts["zip"] = f"{zip_path.stat().st_size / 1048576:.1f} MB"  # the unit the download page uses
```

- `README.md` line 157 says what the tool writes: ``| `.venv/bin/python tools/build_site.py` | the web fonts, `data.js` and the download zip in `public/`, and a record in `content/pages/` for every page; `--pages` writes only the records |``
- The site's `next.config.ts` has one redirect (lines 6 to 8):

```ts
  async redirects() {
    return [{ source: "/:path*", has: [{ type: "host", value: "kerf.kevinliu.studio" }], destination: "https://katagami.kevinliu.studio/:path*", permanent: true }];
  },
```

- The site's `public/download/` holds `Katagami-1.2.zip` and `files.json`. `public/render.js` line 223 prints the zip's name and size from `files.json`, not from the file: `const zipMeta = () => { const z = root.KATAGAMI_FILES.zip; return `${z.file}  ${size(z.bytes)}`; };`
- The address `/download/Katagami-1.2.zip` appears in `download-page.html` line 78 and in more than 300 generated files under `content/` and `public/` (the structured data of every page, the Markdown twins and `llms-full.txt`). None of them changes in this plan, because the address stays.
- The site's `.gitignore` lists `node_modules/`, `.next/`, `next-env.d.ts`, `*.tsbuildinfo` and `.vercel`. Its `README.md` line 122 describes `public/download/` as holding the zip. Its `package.json` has `"build": "next build"` and `"start": "next start -p 3078"`.
- Measured on 2026-11-09: `https://github.com/Kevin-Liu-01/Katagami/releases/download/v1.2/Katagami-1.2.zip` answers 200 after redirects with `content-length: 59022523` and `content-disposition: attachment; filename=Katagami-1.2.zip`. Releases `v1.0` and `v1.1` carry `Katagami-1.0.zip` and `Katagami-1.1.zip`.

Kevin's copy rules apply to the two README rows this plan rewrites: complete declarative sentences where the row has sentences, no dashes, and no new colon, semicolon or aside in the middle of a sentence. Use the text given in the steps word for word.

## Step 0: Kevin decides

Ask the operator this, and wait for the answer:

> The release zip can leave the site repository. Which do you want?
> 1. The site redirects `/download/Katagami-<version>.zip` to the zip on the fonts repository's GitHub release. `build_site.py` writes the zip to `build/release/` for upload and the site keeps only `files.json`.
> 2. The zip stays in the site repository under Git LFS.
> 3. Nothing changes.

Say what option 1 costs, in these words: "The download leaves katagami.kevinliu.studio and is served by GitHub, so it depends on GitHub and on the release existing before the site deploys. Each release needs the zip uploaded to its GitHub release first. The 542 MB already in the site's history stays until someone rewrites history."

Continue only on answer 1. On answer 2 or 3, or with no one to ask, stop, mark this plan BLOCKED or REJECTED in `plans/README.md` with the answer, and do nothing else. This plan does not specify Git LFS.

## Environment

- Work in a new git worktree of `~/repos/Katagami` and a new git worktree of `~/repos/Katagami-Website`, both on branch `advisor/018-release-zip-out-of-site-repo`. Never edit the main checkouts. Never read or commit `.env.local`.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py` (no flag), fontmake or fontbakery. They take 15 minutes to over 3 hours. This plan runs only `tools/build_site.py --downloads` and `--pages`.
- Every generator run needs `KATAGAMI_SITE` set to the absolute path of the site worktree.
- A fresh site worktree has no `node_modules`. This plan needs about 1 GB in all: the site worktree, `pnpm install`, a 59 MB zip and a 59 MB download. Run `df -h /System/Volumes/Data` first. If less than 30 GB is free, tell the operator and wait.
- Stop the server you start in step 5 by its exact process ID. Never use `pkill` or `killall`.
- Do not push, deploy, open a pull request, or create or edit a GitHub release.

```bash
export FONTS_WT="$(git rev-parse --show-toplevel)"        # run inside the fonts worktree
export PY="$HOME/repos/Katagami/.venv/bin/python"
export SITE_WT="$HOME/katagami-worktrees/018-site"        # any folder outside both main checkouts
git -C "$HOME/repos/Katagami-Website" worktree add -b advisor/018-release-zip-out-of-site-repo "$SITE_WT" origin/main
export KATAGAMI_SITE="$SITE_WT"
```

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Parse the generator | `"$PY" -B -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" tools/build_site.py` | exit 0, no output |
| Write the zip and `files.json` | `"$PY" -B tools/build_site.py --downloads` | exit 0. Expect a few minutes and STOP if it passes 20 |
| Rewrite the page records and `site.json` | `"$PY" -B tools/build_site.py --pages` | exit 0 |
| Install the site's packages | `pnpm install --frozen-lockfile` in the site worktree | exit 0 |
| Build the site | `pnpm build` in the site worktree | exit 0 |

## Scope

**In scope** (the only files you should modify):
- Part A: `tools/build_site.py`, and `README.md` line 157 only
- Part B: `next.config.ts`, `.gitignore`, `README.md` line 122 only, the removal of `public/download/Katagami-1.2.zip`, and the files the two generator commands rewrite (`public/download/files.json`, `content/site.json` and the eight hand-written page records under `content/pages/`)

**Out of scope** (do NOT touch, even though they look related):
- Rewriting the site repository's history with `git filter-repo` or any other tool. It needs its own decision from Kevin.
- `public/fonts/`. The web fonts stay in the site.
- `download-page.html` and `public/site.js`. Plan 002 owns the download link and the command bar's action. The address they use stays valid.
- `public/render.js`, `components/SiteFooter.tsx` and `lib/prerender.ts`. They read `files.json` and `site.json`, whose shapes keep every key they use.
- Creating, editing or uploading to a GitHub release. Kevin does that, or approves it, at each release.

## Git workflow

- Fonts branch `advisor/018-release-zip-out-of-site-repo`, messages starting with `Code:` or `Docs:`, for example `Code: the script merge compares the core's axis map with the merged font's at avar's precision`.
- Site branch of the same name, messages of one declarative sentence that says what is now true, for example `Share previews play the hello film without the stray c`.
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>` in both. Stage by explicit path. Do NOT push or open a PR.

## Steps

### Part A: the fonts repository

### Step 1: The generator writes the zip to `build/release/` and reads its size from `files.json`

In `tools/build_site.py`:

1. Below the `ZIP = f"Katagami-{VERSION}.zip"` line, add `RELEASE = ROOT / "build" / "release"  # the zip waits here to be uploaded to the GitHub release; build/ is gitignored`.
2. In `write_downloads()`, replace the six lines quoted in "Current state" (from `out = PUBLIC / "download"` through `zpath = out / ZIP`) with:

```python
    out = PUBLIC / "download"
    out.mkdir(exist_ok=True)
    for old in out.glob("Katagami-*.zip"):
        old.unlink()  # the zip is a release asset now, and the site redirects its address there
    RELEASE.mkdir(parents=True, exist_ok=True)
    zpath = RELEASE / ZIP
```

3. In the `files.json` line, add the asset's address to the `zip` object, so it reads `"zip": {"file": zpath.name, "bytes": zpath.stat().st_size, "files": listing, "url": f"{REPO}/releases/download/v{VERSION}/{ZIP}"}`.
4. After that line, add `print(f"{zpath.relative_to(ROOT)} is the release zip. Upload it to the GitHub release v{VERSION} before the site deploys.")`.
5. In `site_facts()`, replace the three lines quoted in "Current state" with:

```python
    files_json = PUBLIC / "download" / "files.json"
    if files_json.exists():
        facts["zip"] = f"{json.loads(files_json.read_text())['zip']['bytes'] / 1048576:.1f} MB"  # the unit the download page uses
```

6. Change the docstring of `write_downloads()` so its first sentence says the zip goes to `build/release/` and its last sentence, "An older version's zip is removed.", reads "A zip left in the site's download folder is removed."

**Verify**: the parse command exits 0, and `rg -n 'out / ZIP|"download" / ZIP' tools/build_site.py` prints nothing.

### Step 2: Run it and prove the zip is the release asset

```bash
git -C "$SITE_WT" show HEAD:public/download/Katagami-1.2.zip | shasum -a 256 | cut -d' ' -f1 > /tmp/katagami-018-site.sha
"$PY" -B tools/build_site.py --downloads
"$PY" -B tools/build_site.py --pages
gh release download v1.2 --repo Kevin-Liu-01/Katagami --pattern 'Katagami-1.2.zip' --dir /tmp/katagami-018-asset
```

**Verify**:
- `shasum -a 256 build/release/Katagami-1.2.zip | cut -d' ' -f1` equals the content of `/tmp/katagami-018-site.sha`. The rebuilt zip is the one the site has served.
- `shasum -a 256 /tmp/katagami-018-asset/Katagami-1.2.zip | cut -d' ' -f1` prints the same hash. The release asset is that zip too.
- `jq -c '.zip | {file, bytes, url}' "$SITE_WT/public/download/files.json"` prints `{"file":"Katagami-1.2.zip","bytes":59022523,"url":"https://github.com/Kevin-Liu-01/Katagami/releases/download/v1.2/Katagami-1.2.zip"}`.
- `jq -r .zip "$SITE_WT/content/site.json"` prints `56.3 MB`.
- `git -C "$SITE_WT" status --porcelain public/download` prints ` D public/download/Katagami-1.2.zip` and ` M public/download/files.json`.
- `git status --porcelain` in the fonts worktree does not list `build/`.

Then remove the download: `rm -r /tmp/katagami-018-asset`.

### Step 3: Say it in the fonts README

Replace `README.md` line 157 with:

```
| `.venv/bin/python tools/build_site.py` | the web fonts and `data.js` in `public/`, the download zip in `build/release/` for the GitHub release, and a record in `content/pages/` for every page; `--pages` writes only the records |
```

**Verify**: `git diff --stat -- README.md` reports 1 insertion and 1 deletion. Commit Part A with a `Code:` message for the generator and a `Docs:` message for the README.

### Part B: the site repository

### Step 4: Redirect the zip's address and keep zips out of the tree

1. In `next.config.ts`, make `redirects()` return two entries. Keep the first exactly as it is and add the second:

```ts
  async redirects() {
    return [
      { source: "/:path*", has: [{ type: "host", value: "kerf.kevinliu.studio" }], destination: "https://katagami.kevinliu.studio/:path*", permanent: true },
      // the release zip is an asset of the fonts repository's GitHub release, and its address here still works
      { source: "/download/Katagami-:version(\\d+\\.\\d+).zip", destination: "https://github.com/Kevin-Liu-01/Katagami/releases/download/v:version/Katagami-:version.zip", permanent: false },
    ];
  },
```

2. Add the line `public/download/*.zip` to `.gitignore`.
3. Replace `README.md` line 122 with:

```
| `public/download/` | `files.json`, which the download page lists. The zip is an asset of the fonts repository's GitHub release, and `/download/Katagami-<version>.zip` redirects to it |
```

**Verify**: `git -C "$SITE_WT" status --porcelain | /usr/bin/grep -v -E '^ [MD] (next\.config\.ts|\.gitignore|README\.md|content/site\.json|content/pages/[a-z]+\.json|public/download/(files\.json|Katagami-1\.2\.zip))$' | wc -l` prints `0`.

### Step 5: Build the site and check the redirect

In the site worktree:

```bash
pnpm install --frozen-lockfile
pnpm build
node_modules/.bin/next start -p 3178 & echo $! > /tmp/katagami-018.pid
curl -s --retry 15 --retry-connrefused --retry-delay 1 -o /dev/null http://localhost:3178/
```

Port 3178 keeps clear of a dev server on 3078. The site pins pnpm 10.20.0 in `package.json`. If `pnpm install` stops over a version mismatch, do what its message says or stop and report.

**Verify**:
- `curl -sI http://localhost:3178/download/Katagami-1.2.zip | /usr/bin/grep -i -E '^(HTTP|location)'` prints a 307 status line and `location: https://github.com/Kevin-Liu-01/Katagami/releases/download/v1.2/Katagami-1.2.zip`.
- `curl -sI http://localhost:3178/download/Katagami-1.1.zip | /usr/bin/grep -i '^location'` ends in `/releases/download/v1.1/Katagami-1.1.zip`.
- `curl -sIL -o /dev/null -w '%{http_code}\n' http://localhost:3178/download/Katagami-1.2.zip` prints `200`.
- `curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3178/download/files.json` prints `200`, and `curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3178/download/Katagami-latest.zip` prints `404`.
- `curl -s http://localhost:3178/download | rg -c 'Katagami-1\.2\.zip\s+56\.3 MB'` prints at least `1`. The download page still shows the zip's name and size.
- `curl -s http://localhost:3178/ | rg -c '56\.3 MB'` prints at least `1`. The footer still shows the size.

Then stop the server: `kill "$(cat /tmp/katagami-018.pid)"`. Check with `lsof -ti tcp:3178`. If it prints a process ID, run `ps -o pid,command -p <that ID>`, and kill that exact ID only if the command is the `next start -p 3178` you started.

### Step 6: Commit the site side

```bash
git -C "$SITE_WT" add next.config.ts .gitignore README.md content/site.json content/pages public/download/files.json
git -C "$SITE_WT" rm --cached --quiet public/download/Katagami-1.2.zip
git -C "$SITE_WT" diff --cached --stat | tail -3
```

Commit with one sentence, for example `The release zip is served from the GitHub release, and its address here redirects to it`.

**Verify**: `git -C "$SITE_WT" ls-files public/download` prints only `public/download/files.json`, and `git -C "$SITE_WT" status --porcelain` prints nothing. Remove `node_modules` and `.next` from the site worktree when you are done, or remove the worktree after reporting.

## Test plan

Neither repository has a test suite. The verification commands are the tests. Step 2 proves three files are one: the zip the site served, the zip the generator writes and the release asset. Step 5 proves the redirect for the current and an older version, a 404 for a name that is not a version, and that the two places that print the zip's size still do. If the site has a `check` script when you run this plan (plan 006 adds one), run `pnpm check` and expect it to pass.

## Done criteria

ALL must hold:

- [ ] Kevin chose option 1 in step 0, and his answer is quoted in your report.
- [ ] `git -C "$SITE_WT" ls-files 'public/download/*.zip'` prints nothing.
- [ ] The three SHA-256 values in step 2 are equal.
- [ ] `pnpm build` exits 0, and every check in step 5 gave its expected result.
- [ ] No server you started is still running.
- [ ] `git status --porcelain` in the fonts worktree lists only `tools/build_site.py` and `README.md` before your commits.
- [ ] Both branches have their commits, nothing is pushed, and no GitHub release was touched.
- [ ] `plans/README.md` status row updated.

## STOP conditions

Stop and report back if:

- Kevin's answer to step 0 is not option 1, or there is no one to ask.
- `tools/build_site.py` has no `--downloads` flag. Plan 013 has not landed.
- The rebuilt zip's hash differs from the site's zip or from the release asset in step 2. The zip is then not reproducible on this machine, and Kevin decides which file is the release.
- `pnpm build` fails on the new redirect, or the redirect in step 5 answers with a `location` other than the one given. Do not try other patterns.
- `jq -r .zip` on `content/site.json` prints an empty string. `files.json` was not there when the records were written.
- Any command would write inside `~/repos/Katagami` or `~/repos/Katagami-Website` other than the `git worktree` command above.
- A verification fails twice after a reasonable fix attempt.

## Maintenance notes

- Order at every release from now on: build the fonts, run `tools/build_site.py`, upload `build/release/Katagami-<version>.zip` to the GitHub release `v<version>`, and only then push the site. A site that deploys before the asset exists has a download link that fails at GitHub. Plan 014 writes the release checklist and should carry this order.
- `files.json` records the size of the local zip. Before a release ships, compare it with the asset: `gh release view v<version> --repo Kevin-Liu-01/Katagami --json assets` must show the same number of bytes.
- If `RELEASE.md` exists in the fonts repository (plan 014 creates it), it attaches the zip from the site's `public/download/` after the site is pushed. Change those steps to the order above, with the zip taken from `build/release/`.
- The redirect is temporary (307) on purpose, so the zip can move again without browsers holding a permanent redirect.
- A link with the `download` attribute loses that hint when it redirects to another origin. GitHub sends `content-disposition: attachment`, so the browser still downloads the file.
- The redirect also brings back `/download/Katagami-1.0.zip` and `/download/Katagami-1.1.zip`, which have returned 404 since their zips were replaced.
- The site repository keeps its 627 MB of history. Shrinking it means rewriting history and a forced push, and every clone and worktree would need to be made again. That is Kevin's decision and is not planned here.
- `public/fonts/` still adds about 40 MB of web fonts to the site repository at each release.
- A reviewer should read the redirect's `source` pattern closely and try an address with a three-part version, which this pattern does not match.
