# Plan 013: The footer links to a commit GitHub can show, and each font file link points at the release it describes

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md`, unless a reviewer dispatched you and told you they
> maintain the index.
>
> **Drift check (run first)**
> Part A, in the fonts worktree: `git diff --stat b648dbb..HEAD -- tools/build_site.py`
> Part B, in the site worktree: `git diff --stat fca0c77..HEAD -- public/download/files.json content/site.json components/SiteFooter.tsx`
> If any in-scope file changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P3
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none. Plans 008, 010 and 018 edit other parts of `tools/build_site.py`, so line numbers shift once they land.
- **Category**: bug
- **Repository**: Part A changes `Kevin-Liu-01/Katagami` at `~/repos/Katagami` (the generator). Part B commits its regenerated output in `Kevin-Liu-01/Katagami-Website` at `~/repos/Katagami-Website`.
- **Planned at**: fonts commit `b648dbb`, site commit `fca0c77`, 2026-11-09

## Why this matters

The site's footer shows the fonts commit a build came from and links it to GitHub. The generator takes that commit from whatever checkout runs it, pushed or not. Of the 39 values the footer has carried, 5 are on no remote branch (`0f47cc1`, `1a6c9b0`, `9c33e31`, `c04ff71`, `e7b6cc8`), so the link was a GitHub 404, and site commit `29539ac` fixed one such link by hand. The download table has a related fault. It shows each font file's size and glyph count from the local file but links to that file on `main`, so the file a reader gets can differ from the one described as soon as `main` moves. Tags `v1.0`, `v1.1` and `v1.2` exist. After this plan the footer names the newest commit on `origin/main` that the build stands on, and each file link names the release tag or that commit.

## Current state

Part A paths are relative to the fonts repository root. Part B paths are relative to the site repository root.

- `tools/build_site.py` `site_facts()` ends with (lines 718 to 722):

```python
    try:
        facts["commit"] = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        pass
    return facts
```

- `facts` is written to the site's `content/site.json` by `write_site_facts()`, which `write_pages()` calls. Today that file has `"commit": "b648dbb"`.
- The site's `components/SiteFooter.tsx` line 38 renders it: `{facts.commit ? <a href={`${REPO}/commit/${facts.commit}`}>{facts.commit}</a> : null}`. An empty value shows no link.
- `tools/build_site.py` `write_downloads()` (lines 1014 to 1048) writes the zip and `public/download/files.json`. Line 1037 builds every file link:

```python
    raw = lambda path: f"{REPO}/raw/main/{path.relative_to(ROOT).as_posix().replace('[', '%5B').replace(']', '%5D')}"  # noqa: E731
```

  It rewrites the zip only when a font file is newer than the zip (`fresh()`, lines 458 to 460, compares modification times). `files.json` is one line of JSON with the keys `version`, `zip`, `members` (5 entries), `italics` (5) and `cjk` (8). Each entry's `url` looks like `https://github.com/Kevin-Liu-01/Katagami/raw/main/fonts/sans/KatagamiSans%5Bwght%5D.ttf`.
- `VERSION` (line 67) is the string `1.2`, so the release tag is `v1.2`. The tag points at `b648dbb`. `https://github.com/Kevin-Liu-01/Katagami/raw/v1.2/fonts/mono/KatagamiMono%5Bwght%5D.ttf` answered 200 on 2026-11-09.
- The entry point is the last line of the file. There is no way to run `write_downloads()` alone:

```python
    write_pages() if "--pages" in sys.argv else write_data() if "--data" in sys.argv else first_fonts() if "--first" in sys.argv else main()
```

- For 1.2 the site was built and committed about an hour before the GitHub release was published, so a build can run before its tag exists. The design below handles that case without failing.

Conventions to match: helpers in this file have one-line docstrings that say what they return, type hints and long lines. Lambdas carry `# noqa: E731`.

Design decisions, already made:
- The footer's commit is `git merge-base HEAD origin/main`. When HEAD is on `origin/main` that is HEAD. When HEAD is an unpushed or branch commit, it is the newest pushed commit under it, and the tool prints a note to stderr. The tool does not fail, because `--pages` runs after every fragment edit and the fonts checkout is often ahead of the remote then.
- A file link uses the tag `v<VERSION>` when the tag exists and holds the fonts in this checkout. Otherwise it uses the full hash of the commit above when that commit holds these fonts. Otherwise it keeps `main` and prints a note to stderr, which is today's behaviour.

## Environment

- Work in a new git worktree of `~/repos/Katagami` and a new git worktree of `~/repos/Katagami-Website`, both on branch `advisor/013-footer-commit-and-tagged-file-links`. Never edit the main checkouts. Never read or commit `.env.local`.
- A fresh fonts worktree has no `.venv`, `build/` or `vendor/`. They exist, gitignored, in `~/repos/Katagami` and may be read but not written. Run Python as `~/repos/Katagami/.venv/bin/python -B`.
- Never run `tools/build.sh`, a full `tools/build_site.py` (no flag), fontmake or fontbakery. They take 15 minutes to over 3 hours. This plan runs only `tools/build_site.py --downloads` and `--pages`.
- Every generator run needs `KATAGAMI_SITE` set to the absolute path of the site worktree. Without it the tool writes into a new folder beside the fonts worktree.
- `content/pages/`, `content/site.json` and `public/download/files.json` in the site are generated. Never edit them by hand.
- Before creating the site worktree, run `df -h /System/Volumes/Data`. If less than 30 GB is free, tell the operator and wait.
- Do not push, deploy or open a pull request.

```bash
export FONTS_WT="$(git rev-parse --show-toplevel)"        # run inside the fonts worktree
export PY="$HOME/repos/Katagami/.venv/bin/python"
export SITE_WT="$HOME/katagami-worktrees/013-site"        # any folder outside both main checkouts
git -C "$HOME/repos/Katagami-Website" worktree add -b advisor/013-footer-commit-and-tagged-file-links "$SITE_WT" origin/main
export KATAGAMI_SITE="$SITE_WT"
```

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Parse the generator | `"$PY" -B -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" tools/build_site.py` | exit 0, no output |
| Rewrite the page records and `site.json` | `"$PY" -B tools/build_site.py --pages` | exit 0. The run time is not measured. Expect about a minute and STOP if it passes 10 |
| Rewrite `files.json` (new in step 3) | `"$PY" -B tools/build_site.py --downloads` | exit 0. Expect a minute or two and STOP if it passes 15 |
| Date-only check | see below | prints `0` |

The date-only check proves that a run changed nothing under `content/` except dates and the footer's commit:

```bash
git -C "$SITE_WT" diff -U0 -- content | /usr/bin/grep -E '^[+-][^+-]' \
  | sed -E 's/^[+-]//; s/[0-9]{4}-[0-9]{2}-[0-9]{2}/DATE/g; s/"commit": "[0-9a-f]*"/"commit": "HASH"/; s/"download\/files.json": "[0-9a-f]*"/"download\/files.json": "HASH"/' \
  | sort | uniq -u | wc -l
```

## Scope

**In scope** (the only files you should modify):
- Part A: `tools/build_site.py`
- Part B: `public/download/files.json`, `content/site.json` and the eight records `content/pages/{index,about,map,convert,glyphs,features,faq,download}.json`, all rewritten by the two commands. You run the commands. You do not edit these files.

**Out of scope** (do NOT touch, even though they look related):
- `components/SiteFooter.tsx`. It already hides the link when the commit is empty.
- `public/download/Katagami-1.2.zip`. It must come out of this plan byte for byte the same. Plan 018 decides where the zip lives.
- The zip logic and `fresh()` in `write_downloads()`. Change only the `raw` line.
- `README.md`. Plan 012 owns it, and the Maintenance notes list what it should say.

## Git workflow

- Fonts branch `advisor/013-footer-commit-and-tagged-file-links`, messages starting with `Code:`, for example `Code: the script merge compares the core's axis map with the merged font's at avar's precision`.
- Site branch of the same name, one commit, one declarative sentence that says what is now true, for example `Share previews play the hello film without the stray c`.
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>` in both. Stage by explicit path. Do NOT push or open a PR.

## Steps

### Step 1: Record the baseline

Run `"$PY" -B tools/build_site.py --pages`.

**Verify**: the date-only check prints `0`. Run `jq -r .commit "$SITE_WT/content/site.json"` and note what it prints. Before any commit of yours it is `b648dbb`, or whatever `git -C "$FONTS_WT" rev-parse --short HEAD` prints. Then run `git -C "$SITE_WT" checkout -- .`.

### Step 2: Add the git helpers and use them for the footer's commit

In `tools/build_site.py`, add these helpers above `site_facts()`:

```python
def git(*args: str) -> str:
    """One git command in the fonts repository: its output, or "" when git fails."""
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def same_fonts(ref: str) -> bool:
    """True when the fonts and the license at `ref` are the ones in this checkout."""
    return subprocess.run(["git", "-C", str(ROOT), "diff", "--quiet", ref, "--", "fonts", "OFL.txt"], capture_output=True).returncode == 0


def published_commit() -> str:
    """The newest commit on origin/main that this checkout builds on, which GitHub can show; "" when git cannot say."""
    return git("merge-base", "HEAD", "origin/main")
```

Replace the `try` block at the end of `site_facts()` (lines 718 to 721) with:

```python
    base = published_commit()
    facts["commit"] = git("rev-parse", "--short", base) if base else ""
    if base and base != git("rev-parse", "HEAD"):
        print(f"The footer links to {facts['commit']}, the newest commit on origin/main under this checkout. HEAD is not on origin/main.", file=sys.stderr)
```

**Verify**:
- `"$PY" -B -c "import sys; sys.path.insert(0, 'tools'); import build_site as b; print(b.site_facts()['commit'])"` prints the short hash that `git rev-parse --short "$(git merge-base HEAD origin/main)"` prints. With `origin/main` still at the planned commit that is `b648dbb`.
- Commit this step on your branch, then run the same command again. It still prints the same hash, and stderr now carries the line that starts `The footer links to`. Before this plan the footer would have taken your unpushed commit.

### Step 3: File links name the release, and `--downloads` runs that step alone

Add this helper below `published_commit()`:

```python
def fonts_ref() -> str:
    """The ref the download table links each font file at: the release tag, or the published commit, when it
    holds this checkout's fonts, so a link never serves a file other than the one the table describes."""
    tag = f"v{VERSION}"
    if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}^{{commit}}") and same_fonts(tag):
        return tag
    base = published_commit()
    if base and same_fonts(base):
        return base
    print(f"files.json links to main, because neither {tag} nor a commit on origin/main holds this checkout's fonts. "
          "Push the fonts, then run tools/build_site.py --downloads again.", file=sys.stderr)
    return "main"
```

In `write_downloads()`, replace line 1037 with these two lines:

```python
    ref = fonts_ref()
    raw = lambda path: f"{REPO}/raw/{ref}/{path.relative_to(ROOT).as_posix().replace('[', '%5B').replace(']', '%5D')}"  # noqa: E731
```

Change the last line of the file so a `--downloads` flag runs `write_downloads()` alone, and add one comment line above it beside the three that are there:

```python
    # --downloads writes the zip and files.json alone
    write_pages() if "--pages" in sys.argv else write_data() if "--data" in sys.argv else first_fonts() if "--first" in sys.argv else write_downloads() if "--downloads" in sys.argv else main()
```

In the module docstring at the top, add this line after the one about `--data`: ``After a change to the download table's links, `tools/build_site.py --downloads` writes the zip and files.json alone.``

**Verify**:
- The parse command exits 0.
- `"$PY" -B -c "import sys; sys.path.insert(0, 'tools'); import build_site as b; print(b.fonts_ref())"` prints `v1.2`.
- `git tag -l 'v9.9' | wc -l` prints `0`, and `"$PY" -B -c "import sys; sys.path.insert(0, 'tools'); import build_site as b; b.VERSION = '9.9'; print(b.fonts_ref())"` prints the full 40-character hash of `git merge-base HEAD origin/main`. That is the case of a build that runs before its tag exists.

### Step 4: Regenerate `files.json` without rebuilding the zip

The zip is rewritten only when a font file is newer than it. Make it the newest file first, then run the step:

```bash
shasum -a 256 "$SITE_WT/public/download/Katagami-1.2.zip" > /tmp/katagami-zip.before
touch "$SITE_WT/public/download/Katagami-1.2.zip"
"$PY" -B tools/build_site.py --downloads
"$PY" -B tools/build_site.py --pages
```

**Verify**:
- `shasum -a 256 -c /tmp/katagami-zip.before` prints `OK`, and `git -C "$SITE_WT" status --porcelain public/download` prints exactly ` M public/download/files.json`.
- `jq -r '[.members[], .italics[], .cjk[]] | map(select(.url | contains("/raw/v1.2/"))) | length' "$SITE_WT/public/download/files.json"` prints `18`.
- Nothing else in the file changed: `diff <(git -C "$SITE_WT" show HEAD:public/download/files.json | sed 's#/raw/main/#/raw/v1.2/#g') "$SITE_WT/public/download/files.json"` prints nothing.
- Every link answers: `jq -r '[.members[], .italics[], .cjk[]][].url' "$SITE_WT/public/download/files.json" | while read -r u; do curl -sIL -o /dev/null -w '%{http_code}\n' "$u"; done | sort | uniq -c` prints one line, `18 200`.
- `jq -r .commit "$SITE_WT/content/site.json"` prints the hash from step 2, and the date-only check prints `0`.
- `git -C "$SITE_WT" status --porcelain | /usr/bin/grep -v -E '^ M (content/site\.json|content/pages/(index|about|map|convert|glyphs|features|faq|download)\.json|public/download/files\.json)$' | wc -l` prints `0`.

### Step 5: Commit both sides

Commit `tools/build_site.py` in the fonts worktree with a `Code:` message. In the site worktree, stage the files that step 4 lists and commit with one sentence, for example `Each font file link on the download page points at the 1.2 release`.

**Verify**: `git -C "$SITE_WT" log -1 --stat | tail -1` reports 10 files changed. If plan 010 has landed, fewer page records change, because their dates no longer move, and any count from 2 to 10 is right.

## Test plan

Neither repository has a test suite. The verification commands are the tests. Three are regression cases for this plan's faults: an unpushed commit no longer reaches the footer (step 2), a build before its tag falls back to a published commit (step 3), and all 18 file links resolve at the tag (step 4). If `tools/check.py` exists in the fonts repository when you run this plan, run `"$PY" -B tools/check.py` and expect it to pass.

## Done criteria

ALL must hold:

- [ ] `rg -n 'raw/main' tools/build_site.py` prints nothing.
- [ ] `rg -n '"rev-parse", "--short", "HEAD"' tools/build_site.py` prints nothing.
- [ ] `files.json` has 18 links that contain `/raw/v1.2/` and each answers 200.
- [ ] The zip in the site worktree has the SHA-256 it had before.
- [ ] `git status --porcelain` in the fonts worktree lists only `tools/build_site.py` before your commit.
- [ ] Both branches have their commits, and nothing is pushed.
- [ ] `plans/README.md` status row updated.

## STOP conditions

Stop and report back if:

- The code at the lines in "Current state" does not match the excerpts.
- The baseline in step 1 does not print `0`.
- `git merge-base HEAD origin/main` prints nothing in the fonts worktree. The repository then has no `origin/main`, and the fallback needs a decision.
- `fonts_ref()` prints `main` in step 3. Either the tag `v1.2` is gone or the worktree's fonts differ from the tag's, and neither should be true on a branch cut from `b648dbb`.
- The zip's SHA-256 changes in step 4.
- Any link answers something other than 200.
- A verification fails twice after a reasonable fix attempt.

## Maintenance notes

- A release now goes in this order: push the fonts, create and push the tag `v<VERSION>`, then run the site build. If the build runs before the tag exists, the links carry the commit hash instead, which is exact but less readable. Running `tools/build_site.py --downloads` and `--pages` again after tagging switches them to the tag. Plan 014 writes the release checklist and should carry this order.
- `fonts_ref()` checks that the tag exists in the local repository. It does not ask the remote. A tag that was never pushed gives links that fail, and `git ls-remote --tags origin v<VERSION>` is the check before a release ships.
- The footer's commit is now the newest commit on `origin/main` under the checkout, read from the local remote-tracking ref. Run `git fetch origin` first if someone else may have pushed.
- `--downloads` is a new flag. `README.md` line 157 lists only `--pages`, and plan 012 owns that file.
- If `RELEASE.md` exists in the fonts repository (plan 014 creates it), it creates the tag after the site is pushed. Move its tag step before its site build step so it matches the order above.
- Plan 018 moves the zip out of the site repository and edits `write_downloads()` next to the lines this plan changes.
- A reviewer should check the three branches of `fonts_ref()` by reading, since only two of them can be exercised without unpublished fonts.
