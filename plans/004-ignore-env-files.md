# Plan 004: The site repository ignores env files

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in the `plans/README.md` beside this file, unless a reviewer dispatched
> you and told you they maintain the index.
>
> **Drift check (run first)**: `git diff --stat fca0c77..HEAD -- .gitignore`
> If `.gitignore` changed since this plan was written, compare the "Current
> state" excerpt against the live file before proceeding. On a mismatch,
> treat it as a STOP condition.

## Status

- **Priority**: P1
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none
- **Category**: security
- **Repository**: `Kevin-Liu-01/Katagami-Website` (private), local checkout at `~/repos/Katagami-Website`
- **Planned at**: site commit `fca0c77`, 2026-11-09

## Why this matters

The main checkout of the site holds an untracked file named `.env.local`, and the repository's `.gitignore` has no rule for it. One `git add -A` or `git add .` in that checkout would commit whatever the file holds, and a committed credential stays in history after the file is deleted. No env file is tracked today and none was ever added, so one ignore rule closes the gap before it costs anything.

## Current state

- `.gitignore` is the only file this plan changes. It is five lines long today.

```
# .gitignore:1-5
node_modules/
.next/
next-env.d.ts
*.tsbuildinfo
.vercel
```

- Facts checked on 2026-11-09 in the main checkout, without opening the file:
  - `git status --porcelain` listed `?? .env.local`.
  - `git check-ignore -v .env.local` exited 1, which means no rule ignores it.
  - `git ls-files` listed no path that starts with `.env`.
  - `git log origin/main --oneline --diff-filter=A -- '.env*' '**/.env*'` printed nothing, so no env file was ever committed.
  - `git config --global core.excludesfile` is empty, so no global rule covers it either.
- The site's source reads no environment variable except `NODE_ENV` (`app/dev/globe/page.tsx:29` and `components/globe/letter-map.ts:480`). The site therefore needs no `.env.example` file, and this plan adds none.
- Convention to match: `.gitignore` holds one pattern per line with no comments and no blank lines.

### Environment rules for this repository

- Work in a git worktree on branch `advisor/004-ignore-env-files`. If your harness already placed you in a worktree of the site, use it. Otherwise run `git -C ~/repos/Katagami-Website worktree add -b advisor/004-ignore-env-files ~/repos/Katagami-Website/.claude/worktrees/advisor-004-ignore-env-files origin/main` and work there.
- Never edit files in the main checkout at `~/repos/Katagami-Website`.
- Never open, print, copy or commit `.env.local` or any other env file. This plan needs only file names. A fresh worktree has no `.env.local` at all, and every command below works without one.
- This plan needs no `pnpm install`, no build and no server.
- Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Rule matches | `git check-ignore -v .env.local` | one line that starts with `.gitignore:6:.env*`, exit 0 |
| Nothing tracked is newly ignored | `git ls-files -ci --exclude-standard` | no output |
| History holds no env file | `git log --all --oneline --diff-filter=A -- '.env*' '**/.env*'` | no output |

`git check-ignore` tests a path against the rules whether or not the file exists, so these commands work in a fresh worktree.

## Scope

**In scope** (the only file you should modify):
- `.gitignore`

**Out of scope** (do NOT touch, even though they look related):
- `.env.local` in the main checkout. Do not read it, move it or delete it. It belongs to the owner.
- `.vercelignore`. It lists files Vercel should not upload and has nothing to do with git.
- Any new `.env.example` file. The site reads no environment variable, so an example file would describe nothing.
- Git history. This plan does not rewrite history under any condition.

## Git workflow

- Branch: `advisor/004-ignore-env-files`
- One commit. Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`.
- Site commit messages are one declarative sentence that says what is now true. An existing example is "Share previews play the hello film without the stray c". Use: `The repository ignores env files`
- Stage by explicit path: `git add .gitignore`. Read `git diff --cached --stat` before committing.
- Do NOT push or open a pull request unless the operator instructed it.

## Steps

### Step 1: Confirm the starting state

Run the three checks below in the worktree.

**Verify**: `git check-ignore -v .env.local; echo "exit $?"` → no rule line, then `exit 1`
**Verify**: `git ls-files | grep -i -E '(^|/)\.env' ; echo "exit $?"` → no file name, then `exit 1`
**Verify**: `git log --all --oneline --diff-filter=A -- '.env*' '**/.env*'` → no output

If the second or third command prints anything, go to the STOP conditions.

### Step 2: Add the rule

Append one line to `.gitignore` so the file reads:

```
node_modules/
.next/
next-env.d.ts
*.tsbuildinfo
.vercel
.env*
```

Keep the trailing newline. Do not add a `!.env.example` line, because no example file exists.

**Verify**: `git check-ignore -v .env.local` → `.gitignore:6:.env*	.env.local`, exit 0
**Verify**: `git check-ignore -v .env .env.production .env.development.local | wc -l` → `3`
**Verify**: `git ls-files -ci --exclude-standard` → no output, which shows the new rule hides no tracked file

### Step 3: Commit

Run `git add .gitignore`, read `git diff --cached --stat` (it must list `.gitignore` alone with 1 insertion), then commit with the message from "Git workflow".

**Verify**: `git show --stat --format=%s HEAD` → the message, then `.gitignore | 1 +`
**Verify**: `git status --porcelain` → no output

## Test plan

This change has no code path to test. The three `git check-ignore` and `git ls-files` commands in Step 2 are the whole test, and they are repeated in "Done criteria".

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `git check-ignore -v .env.local` prints a line that starts with `.gitignore:6:.env*` and exits 0
- [ ] `git ls-files -ci --exclude-standard` prints nothing
- [ ] `git diff --stat fca0c77..HEAD` lists `.gitignore` and no other file (if other plans landed on the same branch first, `git show --stat HEAD` lists `.gitignore` alone)
- [ ] `git status --porcelain` prints nothing
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- `.gitignore` does not match the excerpt in "Current state".
- Step 1 finds a tracked env file, or a commit that ever added one. Report the file names and the commit hashes only. Never print, quote or summarize the file's contents. A credential that reached history is burned even after the file is removed, so the fix is to rotate that credential at its provider, and that decision belongs to the owner.
- A tracked file becomes ignored by the new rule (`git ls-files -ci --exclude-standard` prints a path).
- Any step would require reading `.env.local`.

## Maintenance notes

- After this lands on `main` and the main checkout pulls it, `git status` there stops listing `.env.local`. The file itself is untouched.
- If the site ever starts reading an environment variable, add an `.env.example` that holds names only and no values, and add the line `!.env.example` after `.env*` so git still tracks the example.
- A reviewer should confirm the diff is one added line and that no env file appears in `git ls-files`.
- Vercel stores the deployed project's variables itself. This repository never needs a committed env file.
