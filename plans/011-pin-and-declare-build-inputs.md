# Plan 011: Every build input is pinned and checked, and every tool the scripts need is declared

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**, in the fonts worktree:
> `git diff --stat b648dbb..HEAD -- tools/build.sh requirements.txt .gitignore README.md tools/og.mjs tools/readme.mjs tools/stills.mjs tools/build_map.py`
> If any of these files changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P2
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none. If plan 008 has landed, `tools/build.sh` has a target allowlist and step 3 adds `fetch` to it.
- **Category**: tech-debt
- **Repository**: `Kevin-Liu-01/Katagami` at `~/repos/Katagami` (the fonts repository)
- **Planned at**: fonts commit `b648dbb`, 2026-11-09

## Why this matters

`SPEC.md` line 23 promises "Reproducible. The fonts are generated from Inter's pinned sources by deterministic scripts." The build does pin Inter and nine Noto files, but it takes 19 Noto script fonts and the 4 Noto CJK fonts from the `main` branch of google/fonts, checks no file's hash, and pins only one of its ten Python packages. Two builds of one commit on different days can therefore differ, and an interrupted download leaves a truncated file that every later run accepts. The tools around the build also lean on things no file declares: a browser driver in another project's folder, a data folder in another project's checkout, fontbakery, Pillow, Node and `cwebp`. After this plan the same commit fetches the same bytes or stops, and a new machine can see what to install.

## Current state

All paths are relative to the fonts repository root.

- `tools/build.sh` lines 10 to 15 clone Inter at `INTER_COMMIT` only when `vendor/inter` is missing. A changed pin is never applied to an existing checkout.
- Lines 17 to 27 fetch 19 Noto script fonts from `main`:

```bash
for entry in "${NOTO[@]}"; do
  dir="notosans${entry%%/*}"; file="${entry##*/}[wdth,wght].ttf"
  url=$(printf %s "$file" | sed 's/\[/%5B/; s/\]/%5D/; s/,/%2C/')
  [[ -f "vendor/noto/$file" ]] || curl -sfL -o "vendor/noto/$file" "https://raw.githubusercontent.com/google/fonts/main/ofl/$dir/$url"
done
```

- Lines 28 to 38 fetch nine more at `NOTO_COMMIT=e7db6ca603fd4862010383ff17ffd6cc4ffac1c0` through the array `NOTO2`, whose entries are `folder/file` pairs such as `notosansvai/NotoSansVai-Regular.ttf`. Lines 39 to 44 fetch `NotoSansSC[wght].ttf`, `TC`, `JP` and `KR` from `main`. Every `curl` writes straight to the final name and is skipped when the file exists.
- Lines 46 to 51 run `glyphs2ufo` only when `build/ufo` or `build/ufo-italic` is missing.
- Measured on 2026-11-09: all 32 files in `~/repos/Katagami/vendor/noto/`, the cache that built Katagami 1.2, are byte for byte the files at google/fonts commit `e7db6ca603fd4862010383ff17ffd6cc4ffac1c0`. Each file's `git hash-object` equals the blob SHA that the GitHub contents API reports at that commit. `~/repos/Katagami/vendor/inter` is at `INTER_COMMIT`. So pinning every Noto file to the existing `NOTO_COMMIT` changes no font.
- `requirements.txt` pins one package:

```
fontmake==3.12.1
glyphsLib
ufoLib2
fonttools[ufo,woff]
skia-pathops
drawbot-skia
uharfbuzz
numpy
chws-tool
glyphsets
```

  The venv that built 1.2 is `~/repos/Katagami/.venv`, on Python 3.14.6. Its `pip freeze` has 80 lines, every one a `name==version` pin. It holds glyphsLib 6.15.0, ufoLib2 0.18.1, fonttools 4.66.1, skia-pathops 0.9.2, drawbot-skia 0.5.1, uharfbuzz 0.56.3, numpy 2.5.3, chws_tool 1.4.5, glyphsets 1.1.0 and fontbakery 1.1.0. It has no Pillow. The system `python3` has Pillow 12.3.0.
- `tools/qa.sh` line 30 runs `.venv/bin/fontbakery`. `tools/readme_shrink.py` line 7 is `from PIL import Image`. Neither package is in `requirements.txt`.
- `tools/og.mjs` line 13, `tools/readme.mjs` line 14 and `tools/stills.mjs` line 23 are the same line, followed by `const CHROME = ...` and `const { chromium } = await import(PW);`:

```js
const PW = process.env.KATAGAMI_PLAYWRIGHT || "/Users/kevinliu/repos/Prototemplate/node_modules/playwright-core/index.mjs";
```

  That folder holds playwright-core 1.62.1. `tools/readme.mjs` line 13 is `const BASE = process.env.BASE || "http://localhost:3077";` and its line 3 says "Serve the site checkout at BASE first (any static server)." The site is a Next.js app that `pnpm start` serves on port 3078, and `tools/stills.mjs` line 22 already defaults to 3078. `tools/stills.mjs` line 35 runs `cwebp`.
- `tools/build_map.py` line 37 defaults its data folder to another project's checkout, which does not exist on this Mac today. `main()` (line 113) creates the output folder before it reads the data:

```python
WORLD = Path(os.environ.get("GT_WORLD", Path.home() / "gt/gt-cloud-wt-langmap/apps/landing/public/world"))
```

- `tools/build_site.py` line 599 runs `node`. `README.md` line 141 says "Python 3.11 or later and git are required."
- `.gitignore` lists `.venv/`, `vendor/`, `build/`, `__pycache__/`, `*.pyc`, `.DS_Store` and `.vercel`.

Kevin's copy rules apply to the README text in step 6: complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, and no dashes. Use the text given there word for word.

## Environment

- Work in a new git worktree of `~/repos/Katagami` on branch `advisor/011-pin-and-declare-build-inputs`. Never edit the main checkout at `~/repos/Katagami`. Never read or commit `.env.local`.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh` with any target but `fetch`, and never run fontmake or fontbakery. A build takes 15 minutes to over 3 hours. `tools/build.sh fetch` is new in this plan. It downloads about 92 MB into your worktree's gitignored `vendor/` and builds nothing.
- Before step 4, run `df -h /System/Volumes/Data`. If less than 30 GB is free, tell the operator and wait.
- Do not push, deploy or open a pull request.

```bash
export FONTS_WT="$(git rev-parse --show-toplevel)"   # run inside the fonts worktree
export PY="$HOME/repos/Katagami/.venv/bin/python"
export CACHE="$HOME/repos/Katagami/vendor/noto"      # read only
```

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Parse the shell script | `bash -n tools/build.sh` | exit 0, no output |
| Check the list against the cache | `(cd "$CACHE" && shasum -a 256 -c "$FONTS_WT/tools/noto.sha256")` | 32 lines ending in `OK`, exit 0 |
| Fetch and check the sources | `tools/build.sh fetch` | exit 0 and a line that starts `Sources fetched and checked` |
| Parse a Node tool | `node --check tools/og.mjs` | exit 0, no output |
| Parse a Python file | `"$PY" -B -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" tools/build_map.py` | exit 0, no output |

## Scope

**In scope** (the only files you should modify):
- `tools/build.sh`
- `tools/noto.sha256` (create)
- `requirements.txt`, `requirements.lock` (create), `requirements-dev.txt` (create)
- `tools/package.json` (create), `tools/package-lock.json` (create), `.gitignore`
- `tools/og.mjs`, `tools/readme.mjs`, `tools/stills.mjs` (only the `PW` and `BASE` lines and the header comments)
- `tools/build_map.py` (only `WORLD`, its docstring line and one check in `main()`)
- `README.md` (only the "Building" section, lines 139 to 161)

**Out of scope** (do NOT touch, even though they look related):
- Every other part of `README.md`, and all of `SPEC.md`. Plan 012 owns them. `SPEC.md` line 259 says the nine came from commit `e7db6ca`, which stays true.
- The site path logic (`SITE`, `PUB`, `next.config.ts`) in the Node tools and in `tools/build_map.py`. Plan 008 owns it.
- `INTER_COMMIT` and `NOTO_COMMIT` themselves. This plan moves no pin.
- The `CHROME` default. It names an installed application, and the README will document the variable.
- `~/repos/Katagami/.venv` and `~/repos/Katagami/vendor`. Read them. Never install into or write to them.

## Git workflow

- Branch: `advisor/011-pin-and-declare-build-inputs`
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`. Messages start with `Code:` or `Docs:` and say what is now true, for example `Code: the script merge compares the core's axis map with the merged font's at avar's precision`.
- Do NOT push or open a PR.

## Steps

### Step 1: Write the SHA-256 list and prove it against the cache

Create `tools/noto.sha256` with exactly these 32 lines, each a hash, two spaces and a file name:

```
63111b5b2e074dd48cc67692e0a2726d86ee94c1c37fe8598257b7b4e87e869e  NotoSansArabic[wdth,wght].ttf
0870908d8318435a5daf1cd280ae15063f990cd9ad60f3e94c734ce9e1ffef71  NotoSansArmenian[wdth,wght].ttf
dcd42978094e584a849c84a51450eeac40c8826057d566ea6d4b9627a403a05a  NotoSansBengali[wdth,wght].ttf
81b0f7e7ca48b28e343bb6a523a066743acedfbb29f374cbe4501e6d5f08f7af  NotoSansCanadianAboriginal[wght].ttf
51990af1bb0df7be8bfe98fda97769cecfa36eee15381e5504df400276abd735  NotoSansCoptic-Regular.ttf
14ec4af41f27482216d1c2229f417ff9b1425e1babb014e57d1d40d03229853e  NotoSansDevanagari[wdth,wght].ttf
0dbccc00b22d180ebd6a4bd8a733918a29e709fa6798023adc3e6cd40da65077  NotoSansEthiopic[wdth,wght].ttf
dc591156f36842d38996c4a7a17fee9bb58e45da3e2cac7a31b7d33de700adb9  NotoSansGeorgian[wdth,wght].ttf
9901d8552f1dd5d2c50dbd4caa6f6e174e74e8264f06594ab259ae6e7b1ac428  NotoSansGujarati[wdth,wght].ttf
1e6f728fa620e566f842d81e220265813faa12771214765d289c98e035adc5f2  NotoSansGurmukhi[wdth,wght].ttf
8ae85e850664b2d319c3b359bbf59b285e0e472afcaf96e34f37810e4b441d1b  NotoSansHanifiRohingya[wght].ttf
7ef36a2c3593758cdb622e1bdef4f84523e92fbc3ccc667438dd80ff54c2de88  NotoSansHebrew[wdth,wght].ttf
c2f3b4d463500a2ddcd3849cded1fceeb9fd6d1c32e6cbecd568453ba50fc68f  NotoSansJP[wght].ttf
194018e6b2b293a7964f037b25c0249ce1418bc9ab3c971060a03aa57861e252  NotoSansKR[wght].ttf
cca4f3b3a8cb12fb261f1b43baf5d2f7f59d90fe123d41f0065ed3a183997ec9  NotoSansKannada[wdth,wght].ttf
f37a8431a0c5d5ed2f81a767417546aca576a81fb7eff9c924d46aecf828f2ca  NotoSansKhmer[wdth,wght].ttf
9608b94603a82d09a8038946f9775242f99e3b3459b7f1e4d5b335b578cd7ab3  NotoSansLao[wdth,wght].ttf
312e0e7c3cc15fa09eb42a8f749eeb246b593ed420e3c81aafe8d910c3a6fb56  NotoSansMalayalam[wdth,wght].ttf
7abbbfbe2514105d7ce94937aee3feb2ba89b73a256c8b77b5866bd9b83e32ec  NotoSansMyanmar[wdth,wght].ttf
97954444367ad6708c36e85a89aec2830720e34968398d9caf07e7c3307c7993  NotoSansNKo-Regular.ttf
c9c31988656f49eccec9588825ab3b5045099c2f850ef98f356f976e8a596b4d  NotoSansOlChiki[wght].ttf
910342275d619081b896b4ed25fd9ad6ff320c25591b810de1fcc4beb153ba82  NotoSansOriya[wdth,wght].ttf
a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da  NotoSansSC[wght].ttf
9bd93e407a278075be403324063bc94a7e306c44de4df81214e932330c22eecf  NotoSansSinhala[wdth,wght].ttf
864727d210d54f2537bbe23b3a839436c3992af72de9322af5270897246bd44f  NotoSansTC[wght].ttf
aa3a9b321f4b0bb2c40203ffbde9af89713227866e0e13f76e5b9eeea727cf88  NotoSansTamil[wdth,wght].ttf
e618af7bf999df192ed4f388eba2e563f2b5015034e9cbb317b5bd793bd7334d  NotoSansTelugu[wdth,wght].ttf
a296795c892a9ec2b0f4d3af315568506ef9fd55920386170992d3935d8866ca  NotoSansThaana[wght].ttf
5a1c559bb539583c8a1fd99d1c5b9491e5e14478c9cd2bd0970d5c3096cc9ef8  NotoSansThai[wdth,wght].ttf
b08755bdee9835ebbca1095460e36a9e2f3ae396919fd0fa2377d9b4a3388f7e  NotoSansTifinagh-Regular.ttf
1ee63dafc2d2a71c42d7bb06259ae1728d8fd155bc752254a1cc5a7002e13a8d  NotoSansVai-Regular.ttf
060ec022b04c306de3f58d051fb0e1cf81a5b610c5910fbfc43bba154c057cda  NotoSerifTibetan[wght].ttf
```

**Verify**: `(cd "$CACHE" && shasum -a 256 -c "$FONTS_WT/tools/noto.sha256")` prints 32 lines that end in `OK` and exits 0, and `wc -l < tools/noto.sha256` prints `32`. A `FAILED` line means the cache is not what this plan measured. That is a STOP condition.

### Step 2: One pinned, checked download path in `tools/build.sh`

Replace lines 10 to 51 (from `INTER_COMMIT=` through the second `glyphs2ufo` block) with the block below. Keep the `NOTO=(...)` and `NOTO2=(...)` arrays exactly as they are today and put them where the two comments say.

```bash
INTER_COMMIT=353b61b9f4430d5f420d56605a6e7993e0941470  # rsms/inter master, 2026-10
if [[ ! -d vendor/inter ]]; then
  git clone --filter=blob:none --no-checkout https://github.com/rsms/inter.git vendor/inter
  git -C vendor/inter sparse-checkout set --no-cone '/src/*' '/LICENSE.txt'
  git -C vendor/inter checkout "$INTER_COMMIT"
elif [[ "$(git -C vendor/inter rev-parse HEAD)" != "$INTER_COMMIT" ]]; then
  # the pin moved since vendor/inter was checked out, so the masters converted from it are stale too
  git -C vendor/inter fetch --filter=blob:none origin "$INTER_COMMIT"
  git -C vendor/inter checkout "$INTER_COMMIT"
  rm -rf build/ufo build/ufo-italic build/ufo.inter-commit build/ufo-italic.inter-commit
fi

# Noto for the scripts Katagami does not draw (SIL OFL 1.1), every file from one google/fonts commit.
# tools/noto.sha256 holds each file's SHA-256, and a file that does not match stops the build.
NOTO_COMMIT=e7db6ca603fd4862010383ff17ffd6cc4ffac1c0
sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
# noto DIR FILE: vendor/noto/FILE from ofl/DIR at NOTO_COMMIT, downloaded once and checked on every run
noto() {
  local dir=$1 file=$2 want got url
  want=$(awk -v f="$file" 'substr($0, 67) == f { print $1 }' tools/noto.sha256)
  [[ -n "$want" ]] || { echo "tools/noto.sha256 has no line for $file." >&2; exit 1; }
  if [[ ! -f "vendor/noto/$file" ]]; then
    url=$(printf %s "$file" | sed 's/\[/%5B/; s/\]/%5D/; s/,/%2C/')
    # a download takes its final name only once it is whole and matches
    curl -sfL -o "vendor/noto/$file.part" "https://raw.githubusercontent.com/google/fonts/$NOTO_COMMIT/ofl/$dir/$url" \
      || { echo "Could not download $file from google/fonts at ${NOTO_COMMIT:0:7}." >&2; exit 1; }
    got=$(sha256 "vendor/noto/$file.part")
    [[ "$got" == "$want" ]] || { echo "The download of $file has SHA-256 $got and tools/noto.sha256 expects $want." >&2; exit 1; }
    mv "vendor/noto/$file.part" "vendor/noto/$file"
  fi
  got=$(sha256 "vendor/noto/$file")
  [[ "$got" == "$want" ]] || { echo "vendor/noto/$file has SHA-256 $got and tools/noto.sha256 expects $want. Delete the file and run again." >&2; exit 1; }
}
mkdir -p vendor/noto
# (the NOTO=(...) array stays here, unchanged)
for entry in "${NOTO[@]}"; do noto "notosans${entry%%/*}" "${entry##*/}[wdth,wght].ttf"; done
# the nine scripts of v0.2; Tibetan exists only as Noto Serif Tibetan
# (the NOTO2=(...) array stays here, unchanged)
for entry in "${NOTO2[@]}"; do noto "${entry%%/*}" "${entry##*/}"; done
for cjk in SC TC JP KR; do noto "notosans$(printf %s "$cjk" | tr '[:upper:]' '[:lower:]')" "NotoSans$cjk[wght].ttf"; done

# Inter's masters as UFOs in build/ufo and build/ufo-italic. A stamp beside each folder names the
# Inter commit it was converted from, and a folder from another commit is converted again.
for dir in ufo ufo-italic; do
  stamp="build/$dir.inter-commit"
  if [[ -d "build/$dir" && -f "$stamp" && "$(cat "$stamp")" != "$INTER_COMMIT" ]]; then rm -rf "build/$dir" "$stamp"; fi
  # a folder converted before the stamps existed is taken as current, because vendor/inter is at the pin
  if [[ -d "build/$dir" && ! -f "$stamp" ]]; then printf '%s\n' "$INTER_COMMIT" > "$stamp"; fi
done

if [[ "$which" == fetch ]]; then
  echo "Sources fetched and checked: Inter at ${INTER_COMMIT:0:7}, $(wc -l < tools/noto.sha256 | tr -d ' ') Noto files at ${NOTO_COMMIT:0:7}."
  exit 0
fi

if [[ ! -d build/ufo ]]; then
  .venv/bin/glyphs2ufo vendor/inter/src/Inter-Roman.glyphspackage -m build/ufo --minimal
  printf '%s\n' "$INTER_COMMIT" > build/ufo.inter-commit
fi
if [[ ! -d build/ufo-italic ]]; then
  .venv/bin/glyphs2ufo vendor/inter/src/Inter-Italic.glyphspackage -m build/ufo-italic --minimal
  printf '%s\n' "$INTER_COMMIT" > build/ufo-italic.inter-commit
fi
```

Add `fetch` to the usage comment on line 3: `# Usage: tools/build.sh [sans|round|text|serif|mono|cjk|all|fetch]`, and add the line `# fetch only downloads and checks the sources.` under line 4.

**Verify**: `bash -n tools/build.sh` exits 0, `rg -n 'fonts/main' tools/build.sh` prints nothing, and `rg -c 'raw.githubusercontent.com' tools/build.sh` prints `1`.

### Step 3: Let `fetch` through the allowlist if there is one

Run `rg -n 'does not build' tools/build.sh`. If it prints a line, plan 008 has landed. Add `fetch` to the first pattern list of that `case` statement, so it reads `all|sans|round|text|serif|mono|cjk|fetch) ;;`. If it prints nothing, do nothing.

**Verify**: `bash -n tools/build.sh` exits 0.

### Step 4: Prove the download path from an empty worktree

Run `df -h /System/Volumes/Data` first. Then, in the fonts worktree, which has no `vendor/`:

1. `tools/build.sh fetch` prints `Sources fetched and checked: Inter at 353b61b, 32 Noto files at e7db6ca.` and exits 0.
2. `ls vendor/noto | wc -l` prints `32`, `ls vendor/noto/*.part 2>/dev/null | wc -l` prints `0`, and `git -C vendor/inter rev-parse HEAD` prints `353b61b9f4430d5f420d56605a6e7993e0941470`.
3. A damaged file stops the run: `printf x >> vendor/noto/NotoSansVai-Regular.ttf; tools/build.sh fetch; echo "exit $?"` prints a message that names `vendor/noto/NotoSansVai-Regular.ttf` and `exit 1`.
4. A deleted file comes back from the pin: `rm vendor/noto/NotoSansVai-Regular.ttf && tools/build.sh fetch` exits 0.
5. A stale conversion is dropped and an unstamped one is adopted: `mkdir -p build/ufo build/ufo-italic && echo 0000 > build/ufo.inter-commit && tools/build.sh fetch && test ! -d build/ufo && cat build/ufo-italic.inter-commit` exits 0 and prints `353b61b9f4430d5f420d56605a6e7993e0941470`.
6. A moved Inter checkout returns to the pin: `git -C vendor/inter checkout -q HEAD~1 && tools/build.sh fetch && git -C vendor/inter rev-parse HEAD` prints the pin again.

**Verify**: all six gave the stated result. Then run `rm -rf vendor build` to free the space. Both folders are gitignored and belong to your worktree.

### Step 5: Pin the Python packages

1. Run `"$PY" -m pip freeze > /tmp/katagami-freeze.txt` and `wc -l < /tmp/katagami-freeze.txt`. Expect about 80 lines, and expect `/usr/bin/grep -c -v '==' /tmp/katagami-freeze.txt` to print `0`.
2. Create `requirements.lock`: three comment lines, then the freeze output unchanged.

```
# The exact packages that built Katagami 1.2, from pip freeze of the build venv under Python 3.14.6 on macOS arm64.
# .venv/bin/pip install -r requirements.lock installs them.
# requirements.txt lists the ten packages the build imports, and requirements-dev.txt the QA tools.
```

3. Rewrite `requirements.txt` so each of its ten lines carries the version the freeze shows. The expected result is below. If the freeze shows another version for a line, use the freeze's and say so in your report.

```
fontmake==3.12.1
glyphsLib==6.15.0
ufoLib2==0.18.1
fonttools[ufo,woff]==4.66.1
skia-pathops==0.9.2
drawbot-skia==0.5.1
uharfbuzz==0.56.3
numpy==2.5.3
chws-tool==1.4.5
glyphsets==1.1.0
```

4. Create `requirements-dev.txt`. Use the Pillow version that `python3 -c "import PIL; print(PIL.__version__)"` prints, which was 12.3.0 when this plan was written.

```
# What the checks and the image tools need beside the build: tools/qa.sh runs fontbakery,
# and tools/readme_shrink.py imports PIL.
-r requirements.txt
fontbakery==1.1.0
Pillow==12.3.0
```

**Verify**: `diff <(sort /tmp/katagami-freeze.txt) <(/usr/bin/grep -v '^#' requirements.lock | sort)` prints nothing. `/usr/bin/grep -c '==' requirements.txt` prints `10`. For each of the ten names, `/usr/bin/grep -i -c "^<name>==" requirements.lock` prints `1`, where `chws-tool` appears in the lock as `chws_tool` and `fonttools[ufo,woff]` as `fonttools`.

### Step 6: Declare the Node tools' packages and fix their defaults

1. Create `tools/package.json`:

```json
{
  "name": "katagami-tools",
  "private": true,
  "type": "module",
  "description": "The Node tools that draw Katagami's social cards, README images and stills.",
  "dependencies": {
    "playwright-core": "1.62.1"
  }
}
```

2. Run `npm install --prefix tools`. It writes `tools/package-lock.json` and `tools/node_modules/`. Add the line `node_modules/` to `.gitignore`.
3. In `tools/og.mjs`, `tools/readme.mjs` and `tools/stills.mjs`, replace the `const PW = ...` line and the `const { chromium } = await import(PW);` line with:

```js
const PW = process.env.KATAGAMI_PLAYWRIGHT || "playwright-core";
const { chromium } = await import(PW).catch(() => {
  console.error("playwright-core is not installed. Run npm install --prefix tools, or set KATAGAMI_PLAYWRIGHT to its index.mjs.");
  process.exit(1);
});
```

   Leave the `const CHROME = ...` line between them where it is.
4. In each file's header comment, replace the sentence that starts "Needs playwright-core" with `Needs playwright-core (npm install --prefix tools) and Chrome; CHROME names another browser.` In `tools/stills.mjs` keep `cwebp` in that sentence: `Needs playwright-core (npm install --prefix tools), Chrome and cwebp; CHROME names another browser.`
5. In `tools/readme.mjs`, change the `BASE` default to `"http://localhost:3078"` and change line 3's "Serve the site checkout at BASE first (any static server)." to "Serve the built site at BASE first (pnpm build && pnpm start)."
6. In `tools/build_map.py`, add `import sys` to the imports, replace line 37 with `WORLD = Path(os.environ.get("GT_WORLD", ""))`, change the docstring's "(GT_WORLD, default the langmap worktree)" to "(GT_WORLD, which has no default)", and add this as the first statement of `main()`. If `require_site()` is already first there, put it second.

```python
    if not os.environ.get("GT_WORLD") or not (WORLD / "units.json").exists():
        sys.exit("Set GT_WORLD to the folder that holds the world language map data. It has units.json, glyphs.json, languages.json and the grids.")
```

**Verify**:
- `for f in og readme stills; do node --check "tools/$f.mjs" || echo "BAD $f"; done` prints nothing.
- `(cd tools && node -e 'import("playwright-core").then((m) => console.log(typeof m.chromium.launch))')` prints `function`.
- `rg -n 'Prototemplate|localhost:3077|gt-cloud' tools/` prints nothing.
- `env -u GT_WORLD "$PY" -B tools/build_map.py; echo "exit $?"` prints the `Set GT_WORLD` message and `exit 1`, and `test ! -e "$(dirname "$FONTS_WT")/Katagami-Website" && echo "nothing written"` prints `nothing written`. If plan 008 has landed, the message about `KATAGAMI_SITE` comes first instead, which is also a pass.
- `git status --porcelain | /usr/bin/grep node_modules` prints nothing.

### Step 7: Say it in the README's Building section

In `README.md`, replace line 141 with:

```
Python 3.11 or later, git and curl are required. The website tools also need Node.js, and the image tools need Google Chrome and `cwebp`.
```

Replace the code block on lines 143 to 149 with:

````
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock   # the exact packages that built Katagami 1.2
tools/build.sh                # every member, roman and Italic, and the CJK companions
tools/build.sh serif          # one member: sans, round, text, serif, mono or cjk
tools/build.sh serif-italic   # one member's Italic (or serif-roman)
tools/build.sh fetch          # only download and check the sources
```
````

Replace the first sentence of line 151 with the two sentences below, and keep the rest of that paragraph:

```
The build fetches Inter's sources at a pinned commit into `vendor/inter` and Noto's fonts at a pinned commit into `vendor/noto`. It checks every Noto file against the SHA-256 list in `tools/noto.sha256` and stops on a file that does not match.
```

After the command table that ends on line 161, add this paragraph:

```
`requirements.lock` was made under Python 3.14, and `requirements.txt` lists the ten packages the build imports. `tools/qa.sh` needs fontbakery and `tools/readme_shrink.py` needs Pillow, and `.venv/bin/pip install -r requirements-dev.txt` installs both. `npm install --prefix tools` installs playwright-core for `og.mjs`, `readme.mjs` and `stills.mjs`. `CHROME` names the browser those three drive, and `BASE` names the address they read the site from, which is `http://localhost:3078` unless you set it. `tools/build_map.py` reads the world language map data from the folder that `GT_WORLD` names, and it has no default.
```

**Verify**: `rg -n 'requirements.lock|noto.sha256|GT_WORLD|npm install --prefix tools' README.md` shows each of the four at least once, and `git diff --stat b648dbb -- README.md` shows changes only between the headings `## Building` and `## Repository`.

## Test plan

The fonts repository has no test suite. Step 4 is the test of the download path: a first fetch into an empty folder, a damaged file, a deleted file, a stale conversion, an unstamped conversion and a moved pin. Step 1 is the proof that pinning changes no font, because the list matches the cache that built 1.2 and step 4 shows the pinned commit serves files that match the list. If `tools/check.py` exists when you run this plan, run `"$PY" -B tools/check.py` and expect it to pass.

## Done criteria

ALL must hold:

- [ ] `rg -n 'google/fonts/main' tools/` prints nothing.
- [ ] `(cd "$CACHE" && shasum -a 256 -c "$FONTS_WT/tools/noto.sha256")` exits 0 with 32 `OK` lines.
- [ ] Step 4's six checks passed, and `vendor/` and `build/` are gone from the worktree.
- [ ] `requirements.lock` equals the venv's freeze, and `requirements.txt` has ten pinned lines.
- [ ] `rg -n 'Prototemplate|localhost:3077|gt-cloud' tools/` prints nothing.
- [ ] `git status --porcelain` lists only files in "In scope", and no `node_modules` path.
- [ ] `plans/README.md` status row updated.

## STOP conditions

Stop and report back if:

- The code at the lines in "Current state" does not match the excerpts.
- Step 1 prints `FAILED` for any file. The cache then differs from the files this plan measured, and pinning could change a font. Kevin decides which bytes are right.
- `tools/build.sh fetch` in step 4 reports a hash mismatch on a fresh download. The pinned commit then does not serve the cached bytes.
- `pip freeze` shows a line without `==`, such as a path or a git address. The lock would not be portable.
- `npm install --prefix tools` wants to write outside `tools/`.
- Any command would write inside `~/repos/Katagami`.
- A verification fails twice after a reasonable fix attempt.

## Maintenance notes

- To move a Noto pin, change `NOTO_COMMIT`, delete `vendor/noto`, run `tools/build.sh fetch` once to see the new hashes fail, and replace `tools/noto.sha256` only after looking at what changed upstream. A new pin can change the merged scripts' glyphs, and any glyph change needs Kevin's approval on a proof.
- To move the Inter pin, change `INTER_COMMIT`. The next run re-checks out `vendor/inter` and converts the masters again.
- `requirements.lock` was made on Python 3.14.6 and macOS arm64. Another platform may need other wheels, and `requirements.txt` is the fallback there.
- A reviewer should confirm that the `NOTO` and `NOTO2` arrays are byte for byte what they were, and that no pin moved.
- `SPEC.md` line 259 could now say that all 32 Noto files come from commit `e7db6ca`. Plan 012 owns that file.
- The image tools still default `CHROME` to the macOS application path. Playwright's `channel: "chrome"` would find Chrome on any system, and that change was left out to keep this plan small.
