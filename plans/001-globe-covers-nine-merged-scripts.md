# Plan 001: The globe and the home slider count the nine scripts merged since 0.2 as covered

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in `plans/README.md` of the fonts repository (`~/repos/Katagami`), unless a
> reviewer dispatched you and told you they maintain the index.
>
> **Drift check (run first)**: `git diff --stat fca0c77..HEAD -- components/globe/scripts.ts components/globe/HomeScripts.tsx components/globe/home-cells.ts components/globe/MapGlobe.tsx README.md`
> If any of these files changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P1
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none
- **Category**: bug
- **Repository**: `Kevin-Liu-01/Katagami-Website` (private), local checkout `~/repos/Katagami-Website`
- **Planned at**: site commit `fca0c77`, 2026-11-09

## Why this matters

Katagami has set Tibetan, Tifinagh, Ol Chiki, Coptic, Hanifi Rohingya, N'Ko, Thaana, Vai and Canadian syllabics since version 0.2. The site's own map data says so: every proportional member covers 234 of 234 languages. The globe view on /map still tells readers that Katagami "does not cover" those nine scripts yet, because one file marks them as missing by hand and never looks at the data. The home page's script slider leaves all nine out for the same reason. After this plan the status of a script comes from the map data alone, so it cannot go stale again.

## Current state

The site is a Next.js 16 app. The files that matter here are all hand-written TypeScript, compiled by `next build`. No generated file changes in this plan.

- `components/globe/scripts.ts` (71 lines) is the list of scripts and the function `wayFor` that says how a member sets a script.
- `components/globe/MapGlobe.tsx` (333 lines) is the globe view on /map. It groups the scripts by `wayFor`.
- `components/globe/home-cells.ts` and `components/globe/HomeScripts.tsx` choose the stops of the home page's script slider.
- `public/map/map.json` is the map's data. `coverage.<member>` lists the letter sets a member covers, and `sets.<key>.script` names each set's script.
- `README.md` line 64 describes the home slider.

`components/globe/scripts.ts:1-4` (the header comment is out of date):

```ts
/* The scripts on the map in the order the scripts page tells them: the three
   Katagami draws in its own design, the nineteen it merges from Noto Sans, the
   four it sets with CJK companion fonts, and the ones it does not cover yet.
   Each name links to its page under /scripts. */
```

`components/globe/scripts.ts:8-10`:

```ts
export type ScriptWay = "drawn" | "merged" | "companion" | "missing";

export type Script = { code: string; name: string; slug: string; way: ScriptWay; rtl?: boolean };
```

`components/globe/scripts.ts:34-55` (the last merged entry, the four companions, the nine stale entries and `wayFor`):

```ts
  { code: "Geor", name: "Georgian", slug: "georgian", way: "merged" },
  { code: "Hans", name: "Simplified Chinese", slug: "chinese-simplified", way: "companion" },
  { code: "Hant", name: "Traditional Chinese", slug: "chinese-traditional", way: "companion" },
  { code: "Jpan", name: "Japanese", slug: "japanese", way: "companion" },
  { code: "Kore", name: "Korean", slug: "korean", way: "companion" },
  { code: "Tibt", name: "Tibetan", slug: "tibetan", way: "missing" },
  { code: "Tfng", name: "Tifinagh", slug: "tifinagh", way: "missing" },
  { code: "Olck", name: "Ol Chiki", slug: "ol-chiki", way: "missing" },
  { code: "Copt", name: "Coptic", slug: "coptic", way: "missing" },
  { code: "Rohg", name: "Hanifi Rohingya", slug: "hanifi-rohingya", way: "missing", rtl: true },
  { code: "Nkoo", name: "N’Ko", slug: "nko", way: "missing", rtl: true },
  { code: "Thaa", name: "Thaana", slug: "thaana", way: "missing", rtl: true },
  { code: "Vaii", name: "Vai", slug: "vai", way: "missing" },
  { code: "Cans", name: "Canadian syllabics", slug: "canadian-syllabics", way: "missing" },
];

/** How `member` sets a script: as the scripts page says, or "missing" when the member covers none of its letter sets. */
export function wayFor(json: MapJson, member: Member, script: Script): ScriptWay {
  if (script.way === "missing") return "missing";
  const covered = json.coverage[member];
  return covered.some((key) => json.sets[key]?.script === script.code) ? script.way : "missing";
}
```

Line 52 is the fault. It returns "missing" for the nine before the data is read.

Every consumer of `SCRIPTS`, `wayFor` and `ScriptWay`, and what each shows after this plan:

- `components/globe/MapGlobe.tsx:289` groups the scripts by `wayFor` and lines 313-318 print one sentence per group. Line 317 is `{missing.length ? <> It does not cover {inline(missing)} yet.</> : null}`. After the plan, Sans, Round, Text and Serif list 28 scripts in the "It merges" sentence and print no "does not cover" sentence. Mono still prints it for 32 scripts, which is true.
- `components/globe/MapGlobe.tsx:260` and `:273` print `waySentence(...)` for a picked language or script. After the plan a picked Tibetan reads "Katagami Sans merges Tibetan from open-source outlines and scales it to Katagami’s x-height."
- `components/globe/MapGlobe.tsx` steps through `SCRIPTS` by array index for the arrows and Play. The index is component state only and is stored nowhere, so moving entries is safe.
- `components/globe/home-cells.ts:18` keeps the scripts where `wayFor(json, "sans", s) !== "missing"`. Today that is 26 scripts. After the plan it is 35.
- `components/globe/HomeScripts.tsx:72` removes the codes in `HOME_SKIPS` from that list, and line 96 prints the readout with `WAY[wayFor(json, "sans", script)]`.
- `components/globe/still.ts` and `components/globe/letter-map.ts` do not import `scripts.ts`. They need no change.

`components/globe/HomeScripts.tsx:27-29`:

```ts
/** Scripts the slider leaves to the Map page: India's regional scripts and Sri Lanka's, so Devanagari and Bengali
    stand for South Asia, and Traditional Chinese, so Simplified Chinese stands for Chinese. */
const HOME_SKIPS = new Set(["Guru", "Telu", "Taml", "Gujr", "Knda", "Mlym", "Orya", "Olck", "Sinh", "Hant"]);
```

Facts measured from `public/map/map.json` and `public/map/grid-1.u16.gz` at `fca0c77`:

- The home slider has 17 stops today (26 covered scripts minus the 9 skip codes that apply). The README's "26 scripts" was never the slider's count.
- With the fix alone the slider would gain 8 stops. Six of them (Tifinagh, Coptic, Hanifi Rohingya, N'Ko, Vai, Canadian syllabics) are the main script of no 1 degree cell. For such a stop `areaOf` in `home-cells.ts` returns null, so the map does not move, shows no label and dims every letter. Ol Chiki is in the same position and is already in `HOME_SKIPS`.
- Tibetan (40 cells) and Thaana (1 cell) have an area and letters for a label. They become real stops.
- So this plan adds the six codes to `HOME_SKIPS`, and the slider ends with 19 stops.

`README.md:64`:

```
- **The map cell** draws the world on a Mercator grid as letters of each place's main language. A slider over the 26 scripts Katagami covers zooms to where each script is written and labels it in its own letters.
```

Conventions to match: two-space indentation, double quotes, one script per line in the same field order as its neighbours, comments as full sentences. The page for the scripts lists the nine in this order: Tifinagh, Ol Chiki, Coptic, Tibetan, Hanifi Rohingya, N'Ko, Thaana, Vai, Canadian syllabics. Use that order.

Copy rules for any text a reader sees (the README sentence in step 4): complete declarative sentences, no colon, semicolon or aside in the middle of a sentence, no dashes. The site names no other typeface outside /about and the library pages. Do not change the wording of `waySentence` or `WAY`.

## Environment

- Work in a git worktree of `~/repos/Katagami-Website` on a new branch `advisor/001-globe-covers-nine-merged-scripts` cut from `origin/main`. If your harness has not put you in one, create it: `git -C ~/repos/Katagami-Website worktree add -b advisor/001-globe-covers-nine-merged-scripts ~/repos/Katagami-Website-advisor-001 origin/main`. Never edit the main checkout at `~/repos/Katagami-Website`.
- Never read or commit `.env.local`.
- A fresh worktree has no `node_modules`. Before `pnpm install`, run `df -h /System/Volumes/Data` and confirm at least 30 GB is free. If not, tell the operator and stop.
- `content/pages/`, `content/site.json` and most of `public/` are generated by tools in the fonts repository. This plan changes none of them and runs no generator.
- Do not start a dev server. Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Install | `pnpm install` | exit 0 |
| The new check | `node scripts/check-home-stops.mjs` | exit 0, last three lines as in step 3 |
| Build and typecheck | `pnpm build` | exit 0. `next build` type-checks every `.ts` and `.tsx` file |

Node must be 22.18 or later, because the check imports a `.ts` file directly. This machine has v24.22.1. The site has no test, lint or typecheck script. `pnpm build` is its only existing check.

## Scope

**In scope** (the only files you should modify):
- `components/globe/scripts.ts`
- `components/globe/HomeScripts.tsx` (the `HOME_SKIPS` comment and list only)
- `scripts/check-home-stops.mjs` (create)
- `README.md` (line 64 only)

**Out of scope** (do NOT touch, even though they look related):
- `components/globe/MapGlobe.tsx`, `home-cells.ts`, `letter-map.ts`, `still.ts`. They read the list and need no change.
- The wording of `waySentence` in `scripts.ts` and of `WAY` in `HomeScripts.tsx`.
- `public/map/*`, `content/*`, `public/scripts/*.md`. They are generated and already correct.
- `package.json`. Another plan adds the scripts that will run this check.

## Git workflow

- Branch: `advisor/001-globe-covers-nine-merged-scripts`.
- Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`.
- One commit. Site commit messages are one declarative sentence that says what is now true, for example "Share previews play the hello film without the stray c". Use: `The globe and the home slider count the nine scripts merged since 0.2 as covered`.
- Stage by explicit path. Do NOT push or open a pull request.

## Steps

### Step 1: Let the data decide what is missing in `components/globe/scripts.ts`

1. Replace the header comment (lines 1-4) with:

```ts
/* The scripts on the map in the order the scripts page tells them: the three
   Katagami draws in its own design, the twenty-eight it merges from Noto and
   the four it sets with CJK companion fonts. A member that covers none of a
   script's letter sets does not cover that script yet, which wayFor reads from
   the map's data. Each name links to its page under /scripts. */
```

2. Change the `Script` type so the list can never say "missing" again:

```ts
/** `way` is how the family sets the script. Whether a member lacks it is read from the data in wayFor, never typed here. */
export type Script = { code: string; name: string; slug: string; way: Exclude<ScriptWay, "missing">; rtl?: boolean };
```

3. Remove the nine entries with `way: "missing"` from the end of `SCRIPTS`, and insert these nine lines directly after the Georgian line and before the Simplified Chinese line. Keep each `rtl: true`.

```ts
  { code: "Tfng", name: "Tifinagh", slug: "tifinagh", way: "merged" },
  { code: "Olck", name: "Ol Chiki", slug: "ol-chiki", way: "merged" },
  { code: "Copt", name: "Coptic", slug: "coptic", way: "merged" },
  { code: "Tibt", name: "Tibetan", slug: "tibetan", way: "merged" },
  { code: "Rohg", name: "Hanifi Rohingya", slug: "hanifi-rohingya", way: "merged", rtl: true },
  { code: "Nkoo", name: "N’Ko", slug: "nko", way: "merged", rtl: true },
  { code: "Thaa", name: "Thaana", slug: "thaana", way: "merged", rtl: true },
  { code: "Vaii", name: "Vai", slug: "vai", way: "merged" },
  { code: "Cans", name: "Canadian syllabics", slug: "canadian-syllabics", way: "merged" },
```

The apostrophe in N’Ko is U+2019, as in the existing line. Move the existing lines rather than retyping them where you can.

4. Delete the line `  if (script.way === "missing") return "missing";` from `wayFor`. Leave the rest of the function and its comment as they are.

**Verify**:
- `rg -c 'way: "merged"' components/globe/scripts.ts` prints `28`.
- `rg -c 'way: "missing"' components/globe/scripts.ts; echo "exit $?"` prints `exit 1` and no count.
- `rg -c '^  \{ code: ' components/globe/scripts.ts` prints `35`.
- `rg -n 'script.way === "missing"' components/globe/scripts.ts; echo "exit $?"` prints `exit 1`.

### Step 2: Leave six more scripts to the Map page in `components/globe/HomeScripts.tsx`

Replace lines 27-29 with:

```ts
/** Scripts the slider leaves to the Map page: India's regional scripts and Sri Lanka's, so Devanagari and Bengali
    stand for South Asia, Traditional Chinese, so Simplified Chinese stands for Chinese, and the scripts that are
    the main script of no 1 degree cell, so the map has no area to fly to (scripts/check-home-stops.mjs). */
const HOME_SKIPS = new Set(["Guru", "Telu", "Taml", "Gujr", "Knda", "Mlym", "Orya", "Olck", "Sinh", "Hant", "Tfng", "Copt", "Rohg", "Nkoo", "Vaii", "Cans"]);
```

**Verify**: `rg -o 'const HOME_SKIPS = new Set\(\[[^]]*' components/globe/HomeScripts.tsx | rg -o '"[A-Za-z]{4}"' | wc -l` prints `16`.

### Step 3: Add the check `scripts/check-home-stops.mjs`

Create the folder `scripts/` and this file. It imports the real `SCRIPTS` and `wayFor`, rebuilds the slider's stops as `home-cells.ts` and `HomeScripts.tsx` do, and fails when a stop has no area or no label letter.

```js
// Lists the home slider's stops the way components/globe/home-cells.ts and HomeScripts.tsx
// choose them, and fails when a stop has no area on the 1 degree grid or no letter for its label.
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { gunzipSync } from "node:zlib";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (rel) => readFileSync(path.join(ROOT, rel));
const { SCRIPTS, wayFor } = await import(pathToFileURL(path.join(ROOT, "components/globe/scripts.ts")).href);
const json = JSON.parse(read("public/map/map.json").toString());
const skips = new Set(read("components/globe/HomeScripts.tsx").toString().match(/const HOME_SKIPS = new Set\(\[([^\]]*)\]\)/)[1].match(/[A-Za-z]{4}/g));
let g = read("public/map/grid-1.u16.gz");
if (g[0] === 0x1f && g[1] === 0x8b) g = gunzipSync(g);
const blends = new Map(JSON.parse(read("public/map/blends-1.json").toString()).map(([id, ...rest]) => [id, rest]));
const top = new Map(); // each cell id's main language row
const topOf = (id) => {
  if (!top.has(id)) {
    let rows = (json.units[id] ?? []).map(([key, permille, tag]) => ({ key, tag, share: permille }));
    if (!json.units[id]) {
      const acc = new Map();
      const rest = blends.get(id) ?? [];
      for (let k = 0; k < rest.length; k += 2) for (const [key, permille, tag] of json.units[rest[k]] ?? []) {
        const row = acc.get(`${key} ${tag}`) ?? { key, tag, share: 0 };
        row.share += permille * rest[k + 1];
        acc.set(`${key} ${tag}`, row);
      }
      rows = [...acc.values()].sort((a, b) => b.share - a.share);
    }
    top.set(id, rows[0]);
  }
  return top.get(id);
};
const cellsOf = new Map(); // script code -> cells whose main language is written in it
for (let i = 0; i < g.length >> 1; i++) {
  const id = g[2 * i] | (g[2 * i + 1] << 8);
  const code = id ? json.sets[topOf(id)?.key ?? ""]?.script : undefined;
  if (code) cellsOf.set(code, (cellsOf.get(code) ?? 0) + 1);
}
const byCode = new Map();
for (const [tag, l] of Object.entries(json.languages).sort((a, b) => b[1].speakers - a[1].speakers)) {
  const code = json.sets[l.sets[0] ?? ""]?.script;
  if (code) byCode.set(code, [...(byCode.get(code) ?? []), tag]);
}
const charset = new Set([...json.charsets.sans].map((c) => c.codePointAt(0)));
const ok = (cp) => charset.has(cp) && (cp < 0x2e80 || (cp >= 0x3400 && cp <= 0x9fff) || (cp >= 0xac00 && cp <= 0xd7af));
const stops = SCRIPTS.filter((s) => wayFor(json, "sans", s) !== "missing" && byCode.has(s.code) && !skips.has(s.code));
let bad = 0;
for (const s of stops) {
  const set = json.sets[json.languages[byCode.get(s.code)[0]].sets[0]];
  const letters = set.glyphs.split(" ").filter((ch) => ch && [...ch].every((c) => ok(c.codePointAt(0)))).length;
  const cells = cellsOf.get(s.code) ?? 0;
  if (!cells || !letters) bad++;
  console.log(`${s.code} ${s.name}: ${cells} cells, ${letters} letters${!cells || !letters ? "  <- no area or no label" : ""}`);
}
console.log(`${stops.length} stops, ${bad} without an area or a label`);
console.log(`missing for sans: ${SCRIPTS.filter((s) => wayFor(json, "sans", s) === "missing").map((s) => s.code).join(" ") || "none"}`);
console.log(`missing for mono: ${SCRIPTS.filter((s) => wayFor(json, "mono", s) === "missing").length}`);
process.exit(bad ? 1 : 0);
```

**Verify**: `node scripts/check-home-stops.mjs | tail -3; echo "exit ${pipestatus[1]}"` prints exactly:

```
19 stops, 0 without an area or a label
missing for sans: none
missing for mono: 32
exit 0
```

In bash use `${PIPESTATUS[0]}` in place of `${pipestatus[1]}`. The full output also lists `Tibt Tibetan: 40 cells, 42 letters` and `Thaa Thaana: 1 cells, 24 letters`. This script was run against `fca0c77` with these edits applied and gave this output.

### Step 4: Correct the README sentence

In `README.md` line 64, replace the sentence `A slider over the 26 scripts Katagami covers zooms to where each script is written and labels it in its own letters.` with `A slider over 19 of the scripts Katagami covers zooms to where each script is written and labels it in its own letters.` Use the number of stops step 3 printed.

**Verify**: `rg -c 'A slider over 19 of the scripts Katagami covers' README.md` prints `1`, and `rg -c '26 scripts' README.md; echo "exit $?"` prints `exit 1`.

### Step 5: Build

Run `pnpm install`, then `pnpm build`.

**Verify**: `pnpm build` exits 0 with no type error. A type error that names `scripts.ts` means an entry still has `way: "missing"`.

### Step 6: Commit

`git add components/globe/scripts.ts components/globe/HomeScripts.tsx scripts/check-home-stops.mjs README.md`, read `git diff --cached --stat`, then commit with the message in "Git workflow".

**Verify**: `git status --short` prints nothing, and `git show --stat --format=%s HEAD` lists exactly those four files.

## Test plan

- The site has no test framework. `scripts/check-home-stops.mjs` is the test for this change. It covers the regression (no script is missing for Sans, 32 are missing for Mono) and the edge case that made six scripts unfit as slider stops (no area on the grid, or no letter the home map can set).
- Verification: `node scripts/check-home-stops.mjs` exits 0 and `pnpm build` exits 0.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `rg -c 'way: "missing"' components/globe/scripts.ts` finds nothing (exit 1)
- [ ] `rg -c 'way: "merged"' components/globe/scripts.ts` prints `28`
- [ ] `node scripts/check-home-stops.mjs` exits 0 and prints `19 stops, 0 without an area or a label` and `missing for sans: none`
- [ ] `pnpm build` exits 0
- [ ] `git diff --stat fca0c77..HEAD --name-only` lists only the four in-scope files
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- The code at the locations in "Current state" does not match the excerpts.
- Step 3 prints a stop count other than 19, or any line ending in `<- no area or no label`. The map data has changed since this plan was written, and which scripts the slider skips is the owner's decision.
- `rg -n 'wayFor|SCRIPTS\b' components app lib` shows a consumer other than `MapGlobe.tsx`, `HomeScripts.tsx`, `home-cells.ts` and the unrelated `const SCRIPTS` in `lib/prerender.ts`.
- `node scripts/check-home-stops.mjs` fails with `ERR_UNKNOWN_FILE_EXTENSION`. Your Node is older than 22.18.
- `pnpm build` fails twice after a reasonable fix attempt.
- The fix appears to require touching an out-of-scope file.

## Maintenance notes

- `HOME_SKIPS` is still a hand-kept list. When `tools/build_map.py` in the fonts repository rewrites `public/map/`, run `node scripts/check-home-stops.mjs` again. A script that gains or loses its last cell changes which stops work. The durable alternative is to filter the stops by `areaOf` in code, which this plan defers because it costs a pass over the grid at load.
- The home map sets no letter above U+2E80 except Han and Hangul (`loadable` in `letter-map.ts:128` and `ok` in `HomeScripts.tsx:181`). Vai and Hanifi Rohingya lie above it, so they would have no label even with an area.
- Plan 006 adds a `check` script to `package.json`. This check belongs in it.
- A reviewer should open /map, choose Globe, and read the scripts paragraph for Katagami Sans and for Katagami Mono. Sans should list 28 merged scripts and no uncovered one. Mono should list 32 uncovered scripts.
- A future member or script needs one line in `SCRIPTS` and nothing else here.
