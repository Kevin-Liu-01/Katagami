# Plan 003: The site runs a Next.js release with no open advisory

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in the `plans/README.md` beside this file, unless a reviewer dispatched
> you and told you they maintain the index.
>
> **Drift check (run first)**: `git diff --stat fca0c77..HEAD -- package.json pnpm-lock.yaml pnpm-workspace.yaml proxy.ts next.config.ts`
> If any of these files changed since this plan was written, compare the
> "Current state" excerpts against the live files before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P1
- **Effort**: S
- **Risk**: LOW to MED (a framework minor version changes, so the build and every route are rechecked)
- **Depends on**: none
- **Category**: security
- **Repository**: `Kevin-Liu-01/Katagami-Website` (private), local checkout at `~/repos/Katagami-Website`
- **Planned at**: site commit `fca0c77`, 2026-11-09

## Why this matters

The site pins `next` at 16.2.12. On 2026-11-09 `pnpm audit --prod` reported 18 advisories against that lockfile: 5 critical, 7 high, 5 moderate and 1 low. Every one is fixed by `next` 16.4.1, which also brings in patched `postcss` and `sharp`. The site uses none of the affected features today, so the exposure is limited, but the site deploys from every push and the fix is one version number.

## Current state

- `package.json` pins every dependency to an exact version. Keep that style.

```json
// package.json:5 and 11-15
  "packageManager": "pnpm@10.20.0",
  "dependencies": {
    "next": "16.2.12",
    "react": "19.2.7",
    "react-dom": "19.2.7"
  },
```

- `pnpm-lock.yaml` (lockfile version 9.0) resolves `next@16.2.12`, `postcss@8.4.31` and `sharp@0.34.5`. `next` 16.4.1 depends on `postcss` 8.5.23 and optionally on `sharp` `^0.35.5` (read from the npm registry on 2026-11-09). The 16.4 line had releases 16.4.0 to 16.4.6 on that day.
- `pnpm-workspace.yaml:1-5` tells pnpm not to run the install script of `sharp`. `package.json:22-26` says the same. Leave both.
- The advisories the audit listed, with the release that fixes each. This table is for checking the audit output, not for study.

| Package | Severity | Advisory | Title as the audit prints it | Fixed in |
|---|---|---|---|---|
| next | critical | GHSA-p293-qw3h-jr36 | Unauthenticated Remote Code Execution on windows-hosted servers | 16.3.3 |
| next | critical | GHSA-2xp9-vwfh-vxw4 | Unauthenticated Remote Code Execution in Image Optimization API (AVIF) | 16.3.3 |
| next | critical | GHSA-vcvr-r3jv-pc5j | Remote Code Execution in next/og ImageResponse | 16.3.6 |
| next | critical | GHSA-2464-fhr4-w9xw | Unauthenticated Remote Code Execution in Image Optimization API (SVG) | 16.4.1 |
| next | critical | GHSA-673q-mjm6-r5xr | Unauthenticated Remote Code Execution in `use cache` functions | 16.4.1 |
| next | high | GHSA-cjq9-62q9-8jv4 | Server-Side Request Forgery in Image Optimization | 16.3.8 |
| next | high | GHSA-p3m5-59mp-jv5r | Denial of Service in App Router using Server Actions | 16.4.1 |
| next | moderate | GHSA-4jqv-mc3x-m676 | Cache poisoning of SSG and ISR pages in self-hosted applications | 16.3.8 |
| next | moderate | GHSA-f87g-xv8r-7p7x | Information disclosure in App Router metadata image routes | 16.3.8 |
| next | moderate | GHSA-mcj8-r9mp-w47p | Cache poisoning in SSG/ISR rendering | 16.3.8 |
| next | low | GHSA-39w2-rjm5-chcv | Information disclosure in the development server's MCP endpoint | 16.3.8 |
| postcss | high | GHSA-6g55-p6wh-862q | Arbitrary file read through source map loading | 8.5.12 |
| postcss | high | GHSA-r28c-9q8g-f849 | Path traversal in previous source map loading | 8.5.18 |
| postcss | moderate | GHSA-qx2v-qp2m-jg93 | XSS through unescaped `</style>` in stringify output | 8.5.10 |
| postcss | moderate | GHSA-fxqj-rqcc-2cmp | Incomplete fix of GHSA-6g55-p6wh-862q | 8.5.23 |
| sharp | high | GHSA-f88m-g3jw-g9cj | Inherited vulnerabilities in libvips | 0.35.0 |
| sharp | high | GHSA-rgj7-g3m4-5g8c | Vulnerabilities in libheif | 0.35.4 |
| sharp | high | GHSA-wq5f-xc86-pv6w | Vulnerability in librsvg dependency | 0.35.5 |

- The site does not use `next/image`, `next/og`, `"use cache"` or Server Actions. A search of `app/`, `components/`, `lib/`, `proxy.ts` and `next.config.ts` found none of them.
- Three places lean on framework behaviour that a minor release could change. Each gets a check in Step 5.
  - `proxy.ts` is the Next 16 name for request middleware. It rewrites a request that sends `Accept: text/markdown` to the page's Markdown twin.

```ts
// proxy.ts:5-11
export const config = { matcher: ["/", "/((?!api/|fonts/|og/|map/|download/|_next/)[^.]*)"] };

export function proxy(request: NextRequest) {
  if (!/text\/markdown/i.test(request.headers.get("accept") || "")) return NextResponse.next();
  const path = request.nextUrl.pathname === "/" ? "/index" : request.nextUrl.pathname.replace(/\/+$/, "");
  return NextResponse.rewrite(new URL(`${path}.md`, request.url));
}
```

  - `next.config.ts:6-8` redirects the old host `kerf.kevinliu.studio`, and `next.config.ts:9-23` sets headers. The two that matter most are open CORS on `/fonts/` (line 13) and a one-year immutable cache for any `.css`, `.js` or `.woff2` URL that carries a `v` query (line 21).
  - `app/[[...slug]]/page.tsx:51` and `:70` render `<link rel="expect" href="#first-screen" blocking="render">`, and `app/layout.tsx:33` adds a script with `blocking="render"`. `page.tsx:66-67` and `layout.tsx:51` use React's `precedence` on stylesheets. All eight page fragments contain `id="first-screen"`.
- `tsconfig.json` needs no change. `pnpm exec tsc --noEmit --incremental false` exited 0 at `fca0c77` with the 16.2.12 types.

### Environment rules for this repository

- Work in a git worktree on branch `advisor/003-upgrade-next-past-advisories`. If your harness already placed you in a worktree of the site, use it. Otherwise run `git -C ~/repos/Katagami-Website worktree add -b advisor/003-upgrade-next-past-advisories ~/repos/Katagami-Website/.claude/worktrees/advisor-003-upgrade-next origin/main` and work there.
- Never edit the main checkout at `~/repos/Katagami-Website`. Never read or commit `.env.local`. The build needs no env file.
- A fresh worktree has no `node_modules`. Before `pnpm install`, run `df -h /System/Volumes/Data`. If less than 30 GB is free, tell the operator and wait.
- `content/pages/`, `content/site.json` and most of `public/` are generated by tools in the fonts repository. This plan regenerates nothing and edits none of them.
- The machine's own pnpm is 11.15.1, but inside this repository `pnpm -v` prints `10.20.0`, because pnpm reads the `packageManager` field and switches. Vercel uses the same field. Use plain `pnpm` and do not change `packageManager`.
- Stop every server you start by its exact process ID. Never use `pkill` or `killall`.
- Do not push, deploy or open a pull request. Vercel deploys every push to `main`, so a push is the owner's decision.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| pnpm version in the tree | `pnpm -v` | `10.20.0` |
| Install from the lockfile | `pnpm install --frozen-lockfile` | exit 0 |
| Install after the bump | `pnpm install` | exit 0, lockfile rewritten |
| Audit | `pnpm audit --prod` | `No known vulnerabilities found`, exit 0 |
| Build | `pnpm build` | exit 0 |
| Typecheck | `pnpm exec tsc --noEmit --incremental false` | exit 0, no output |

The site has no test, lint or typecheck script at `fca0c77`. `pnpm build` is its only existing check.

## Scope

**In scope** (the only files you should modify):
- `package.json` (the `next` version on line 12 only)
- `pnpm-lock.yaml` (rewritten by `pnpm install`, never by hand)

**Out of scope** (do NOT touch, even though they look related):
- `react`, `react-dom`, `typescript` and the `@types` packages. They have no advisory and are current.
- `proxy.ts`, `next.config.ts`, `app/`, `components/`, `lib/`. If the new release needs a change in any of them, that is a STOP condition, not a task.
- `pnpm-workspace.yaml` and the `pnpm` block of `package.json`. `sharp` must stay unbuilt.
- The `packageManager` field.
- A jump to 16.5 or later, or to 17. That is a separate decision.

## Git workflow

- Branch: `advisor/003-upgrade-next-past-advisories`
- One commit. Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`.
- Site commit messages are one declarative sentence that says what is now true, for example "Share previews play the hello film without the stray c". Use: `The site runs Next.js 16.4.1, which clears the 18 advisories against 16.2.12` (change the version if Step 4 raised it).
- Stage by explicit path: `git add package.json pnpm-lock.yaml`. Read `git diff --cached --stat` before committing.
- Do NOT push or open a pull request unless the operator instructed it.

## Steps

### Step 1: Build the baseline on 16.2.12

```bash
pnpm -v
pnpm install --frozen-lockfile
BASE="$(mktemp -d)"; echo "$BASE"
pnpm build 2>&1 | tee "$BASE/build-before.txt"
```

Keep the value of `BASE`. Every later step uses it. The build prerenders 315 pages and takes a few minutes.

**Verify**: `pnpm -v` → `10.20.0`
**Verify**: `tail -30 "$BASE/build-before.txt"` → a route table that starts at a line beginning `Route (app)` and lists `/[[...slug]]`, `/api/fetch`, `/dev/globe` and `/globe/still/[file]`, with no error

### Step 2: Record how the routes behave on 16.2.12

Write the check script once. It prints the status and the headers that matter for nine requests.

```bash
cat > "$BASE/checks.sh" <<'EOF'
#!/usr/bin/env bash
# usage: checks.sh PORT
H="http://localhost:$1"
show() { echo "== $*"; curl -s -o /dev/null -D - "$@" | tr -d '\r' | grep -i -E '^(HTTP/|content-type:|cache-control:|access-control-allow-origin:|location:|vary:|x-robots-tag:)' | sort; }
show "$H/"
show -H 'Accept: text/markdown' "$H/about"
show -H 'Accept: text/markdown' "$H/"
show "$H/site.js?v=x"
show "$H/fonts/katagami.css"
show -H 'Host: kerf.kevinliu.studio' "$H/about"
show "$H/dev/globe"
show "$H/globe/still/mini.svg"
show "$H/api/fetch?url=http://127.0.0.1/"
echo "== blocking=render count on /: $(curl -s "$H/" | grep -o 'blocking="render"' | wc -l | tr -d ' ')"
echo "== first line of /about as Markdown: $(curl -s -H 'Accept: text/markdown' "$H/about" | head -1)"
EOF
node node_modules/next/dist/bin/next start -p 3098 > "$BASE/server-before.log" 2>&1 & echo $! > "$BASE/server.pid"
curl --retry 30 --retry-connrefused --retry-delay 1 -s -o /dev/null http://localhost:3098/
bash "$BASE/checks.sh" 3098 | tee "$BASE/checks-before.txt"
kill "$(cat "$BASE/server.pid")"
```

If port 3098 is taken, use another free port in both places.

Header names may print with capitals, so the checks below ignore case.

**Verify**: `grep -c '^== ' "$BASE/checks-before.txt"` → `11`
**Verify**: `grep -c '^== first line of /about as Markdown: # About Katagami' "$BASE/checks-before.txt"` → `1`, which shows `proxy.ts` served the Markdown twin
**Verify**: `grep -i -c 'max-age=31536000, immutable' "$BASE/checks-before.txt"` → `1`, the stamped `site.js`
**Verify**: `grep -i -c 'location: https://katagami.kevinliu.studio/about' "$BASE/checks-before.txt"` → `1`, the old host's redirect
**Verify**: `grep -c -E '^HTTP/[0-9.]+ (308|400|404)' "$BASE/checks-before.txt"` → `3`: the redirect, the relay refusing a loopback address, and `/dev/globe` outside development
**Verify**: `grep -i -c 'access-control-allow-origin: \*' "$BASE/checks-before.txt"` → `1` or more, the fonts stylesheet
**Verify**: `curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3098/` → `000`, which shows the server is stopped

If a baseline value differs from these, the site already behaves differently from what this plan assumes. That is a STOP condition. The other lines of the file (content types, `Vary`, the `blocking="render"` count) are not judged here. Step 5 only requires that they stay the same.

### Step 3: Set the new version and rewrite the lockfile

Edit `package.json` line 12 from `"next": "16.2.12",` to `"next": "16.4.1",`. Change nothing else in the file. Then run `pnpm install`.

**Verify**: `git diff --stat` → exactly `package.json` and `pnpm-lock.yaml`
**Verify**: `grep -n -E "^  (next|postcss|sharp)@" pnpm-lock.yaml` → `next@16.4.1`, a `postcss@8.5.23` or later 8.5 release, and a `sharp@0.35.5` or later 0.35 release
**Verify**: `git diff pnpm-workspace.yaml | wc -l` → `0`

If pnpm prints a notice about ignored build scripts that names any package other than `sharp`, do not approve it. That is a STOP condition.

### Step 4: Run the audit

```bash
pnpm audit --prod
```

**Verify**: the output is `No known vulnerabilities found` and the exit code is 0.

If the audit still lists an advisory for `next`, `postcss` or `sharp`, read its "Patched versions" line. If the fix is a 16.4 release, set `next` to the lowest 16.4 release that satisfies every listed advisory, run `pnpm install` and the audit again, and repeat until the audit is clean. If the fix needs 16.5 or later, or the advisory is for another package, stop and report.

### Step 5: Build on the new version and compare

```bash
pnpm build 2>&1 | tee "$BASE/build-after.txt"
pnpm exec tsc --noEmit --incremental false
node node_modules/next/dist/bin/next start -p 3098 > "$BASE/server-after.log" 2>&1 & echo $! > "$BASE/server.pid"
curl --retry 30 --retry-connrefused --retry-delay 1 -s -o /dev/null http://localhost:3098/
bash "$BASE/checks.sh" 3098 > "$BASE/checks-after.txt"
kill "$(cat "$BASE/server.pid")"
diff "$BASE/checks-before.txt" "$BASE/checks-after.txt" && echo SAME-BEHAVIOUR
sed -n '/^Route (app)/,$p' "$BASE/build-before.txt" | sed -E 's/[0-9.]+ ?(B|kB|MB|ms|s)//g' > "$BASE/routes-before.txt"
sed -n '/^Route (app)/,$p' "$BASE/build-after.txt" | sed -E 's/[0-9.]+ ?(B|kB|MB|ms|s)//g' > "$BASE/routes-after.txt"
diff "$BASE/routes-before.txt" "$BASE/routes-after.txt" && echo SAME-ROUTES
grep -i -E 'warn|deprecat' "$BASE/build-after.txt" | sort -u > "$BASE/warn-after.txt"; grep -i -E 'warn|deprecat' "$BASE/build-before.txt" | sort -u > "$BASE/warn-before.txt"; diff "$BASE/warn-before.txt" "$BASE/warn-after.txt" && echo SAME-WARNINGS
```

**Verify**: `pnpm build` exits 0 and `pnpm exec tsc --noEmit --incremental false` exits 0 with no output
**Verify**: the first `diff` prints nothing and the shell prints `SAME-BEHAVIOUR`
**Verify**: the second `diff` prints nothing and the shell prints `SAME-ROUTES`. A route that changed its symbol (static to dynamic, for example) or a missing `Proxy` line is a STOP condition. A difference that is only a size or a time is not.
**Verify**: the third `diff` prints `SAME-WARNINGS`. A new warning that names `proxy`, `middleware`, `headers`, `redirects`, `blocking` or `precedence` is a STOP condition. Report any other new warning in your summary and continue.
**Verify**: `curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3098/` → `000`

### Step 6: Commit

```bash
git add package.json pnpm-lock.yaml
git diff --cached --stat
git commit -m "The site runs Next.js 16.4.1, which clears the 18 advisories against 16.2.12"
rm -r "$BASE"
```

**Verify**: `git show --stat --format=%s HEAD` → the message, then `package.json` and `pnpm-lock.yaml` only
**Verify**: `git status --porcelain` → no output

## Test plan

The site has no test suite, so this plan writes no test. Its proof is the before and after comparison in Step 5: the same eleven check lines, the same route table, a clean audit and a clean typecheck. If plan 005 or plan 006 has already added a `test` or `check` script to `package.json`, also run `pnpm run --if-present test` and `pnpm run --if-present check` after Step 5, and both must exit 0.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `pnpm audit --prod` prints `No known vulnerabilities found` and exits 0
- [ ] `grep -c '"next": "16.4.' package.json` prints `1`
- [ ] `pnpm build` exits 0
- [ ] `pnpm exec tsc --noEmit --incremental false` exits 0
- [ ] Step 5 printed `SAME-BEHAVIOUR` and `SAME-ROUTES`
- [ ] `git show --stat HEAD` lists `package.json` and `pnpm-lock.yaml` and no other file
- [ ] No server started by this plan is still running (`curl` to the port returns `000`)
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- `package.json`, `proxy.ts` or `next.config.ts` does not match the excerpts in "Current state".
- `pnpm -v` inside the worktree prints anything but `10.20.0`. The lockfile must be written by the version Vercel uses.
- The baseline in Step 2 does not show the expected values.
- The audit is not clean on any 16.4 release, or cleaning it needs a release outside 16.4.
- `pnpm build` or the typecheck fails on the new version. Do not edit source files to make it pass.
- Step 5 shows a behaviour difference, a route table difference or a new warning about `proxy`, `headers`, `redirects`, `blocking` or `precedence`.
- pnpm asks to run an install script for a package other than `sharp`.
- Less than 30 GB of disk is free before `pnpm install`.

## Maintenance notes

- `next` is pinned exactly, so advisories return as new ones are published. Run `pnpm audit --prod` before each release of the site. Plan 006 proposes a one-command check that could carry it later.
- The site does not use `next/image`. Setting `images: { unoptimized: true }` in `next.config.ts` would switch the image optimizer off altogether. That is a deferred option, not part of this plan.
- A reviewer should read the `pnpm-lock.yaml` diff for the three packages named in Step 3 and confirm no unrelated package jumped a major version.
- After the owner pushes, the first Vercel deployment on the new version deserves one look at `/`, `/map` and `/convert` in a browser, because this plan checks headers and status codes, not rendering.
