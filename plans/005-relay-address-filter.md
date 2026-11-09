# Plan 005: Font-ify's relay reaches public addresses only, and tests prove it

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report. Do not improvise. When done, update the status row for this plan
> in the `plans/README.md` beside this file, unless a reviewer dispatched
> you and told you they maintain the index.
>
> **Drift check (run first)**: `git diff --stat fca0c77..HEAD -- app/api/fetch/route.ts package.json README.md lib tests`
> If any in-scope file changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding. On a
> mismatch, treat it as a STOP condition. A change to the `next` version in
> `package.json` from plan 003 is expected and is not drift.

## Status

- **Priority**: P1
- **Effort**: M
- **Risk**: LOW to MED (the relay's request is rewritten, so Step 6 rechecks it against real sites)
- **Depends on**: none. Plan 003 may land before or after it.
- **Category**: security
- **Repository**: `Kevin-Liu-01/Katagami-Website` (private), local checkout at `~/repos/Katagami-Website`
- **Planned at**: site commit `fca0c77`, 2026-11-09

## Why this matters

`/api/fetch` is the one place where the site makes a request to an address a visitor types. It must reach the public internet and nothing else. Its address test has two gaps. It misreads several IPv6 forms that wrap a private IPv4 address, so it classes them as public. It also checks a host's DNS answer in one step and lets `fetch` resolve the host again in another, so the address that was checked is not always the address that is used. This plan moves the test into a module that plain Node can test, makes it refuse everything that is not plainly public, makes the connection use the address that was checked, and sends the open CORS header only where it is needed.

## Current state

- `app/api/fetch/route.ts` (111 lines) holds the whole relay: the address test, the redirect loop, the content type rules and the response. It is the only file that calls the address test.

```ts
// app/api/fetch/route.ts:26-31
const BASE_HEADERS = {
  "access-control-allow-origin": "*",
  "access-control-expose-headers": "x-final-url, x-source-type",
  "content-security-policy": "default-src 'none'; sandbox",
  "x-content-type-options": "nosniff",
};
```

```ts
// app/api/fetch/route.ts:33-42
function privateIP(ip: string): boolean {
  if (isIP(ip) === 4) {
    const [a, b] = ip.split(".").map(Number);
    return a === 0 || a === 10 || a === 127 || a >= 224 || (a === 100 && b >= 64 && b < 128) ||
      (a === 169 && b === 254) || (a === 172 && b >= 16 && b < 32) || (a === 192 && b === 168) || (a === 198 && (b === 18 || b === 19));
  }
  const v6 = ip.toLowerCase();
  if (v6.startsWith("::ffff:")) return privateIP(v6.slice(7));
  return v6 === "::" || v6 === "::1" || /^(fc|fd|fe[89ab])/.test(v6);
}
```

```ts
// app/api/fetch/route.ts:51-52 and 67-71
  const addresses: { address: string }[] = isIP(host) ? [{ address: host }] : await lookup(host, { all: true }).catch(() => []);
  if (!addresses.length || addresses.some((a) => privateIP(a.address))) return null;
...
      response = await fetch(url, {
        redirect: "manual",
        headers: { "user-agent": UA, accept: "text/html,text/css,font/woff2,*/*;q=0.8" },
        signal: AbortSignal.timeout(TIMEOUT_MS),
      });
```

- The first gap, measured on 2026-11-09 by running this exact function on what `new URL` makes of each host. `new URL` rewrites an IPv4-mapped host into hex groups, so line 40 hands `7f00:1` to itself, which is no IPv4 address, and the function answers "public".

| Host as typed | Host after `new URL` | Refused today |
|---|---|---|
| `[::ffff:127.0.0.1]` | `::ffff:7f00:1` | no |
| `[::ffff:10.0.0.1]` | `::ffff:a00:1` | no |
| `[::ffff:169.254.169.254]` | `::ffff:a9fe:a9fe` | no |
| `[64:ff9b::7f00:1]` | `64:ff9b::7f00:1` | no |
| `[fec0::1]` | `fec0::1` | no |
| `[ff02::1]` | `ff02::1` | no |
| `2130706433` | `127.0.0.1` | yes |
| `0x7f.1` | `127.0.0.1` | yes |
| `[::1]` | `::1` | yes |

- The second gap: line 51 resolves the host and checks the answer, and `fetch` on line 67 resolves it again by itself. A name whose answer changes between the two is checked with one address and fetched with another.
- Who calls the relay, read from the code:
  - `public/fontify.js:15-24` builds the relay's address from `location.href` and fetches pages and stylesheets with `fetch`. `convert-page.html:333` and `page.html:1732` are its only callers, and both are this site's own pages. These requests are same-origin and need no CORS header.
  - `convert-page.html:381` and `page.html:1717` pass `fontURL: relayed`, and `public/katagami-apply.js:141-146` then rewrites every font file address in the converted page to go through the relay. Those fonts load inside a preview frame with `sandbox="allow-scripts"` (`convert-page.html:229-230`, `page.html:771-772`), whose origin is opaque, and inside a downloaded copy of the page. A font load from another origin needs CORS. So font responses must keep `access-control-allow-origin: *`.
  - `public/katagami-apply.js`, which is also the bookmarklet, never calls the relay.
- Conclusion for the header: fonts keep the open CORS header, and pages, stylesheets and error messages lose it. The `access-control-expose-headers` line matters only to cross-origin readers of `x-final-url`, and the only reader is same-origin, so it goes too.
- Conventions in this repository that the new code must match: TypeScript in strict mode, two-space indent, double quotes, semicolons, a block comment at the top of each module that says what it is for, short comments that explain why, and no new dependency. `lib/content.ts` and `lib/prerender.ts` are the existing modules under `lib/`. Imports inside the app use the `@/` alias (`tsconfig.json:25-29`).
- The site has no test runner. Node on this machine is v24.22.1, and `node --test` runs a `.mjs` test that imports a `.ts` file directly, because Node strips the types. Three limits follow, and the module below respects them: the imported `.ts` file may use only Node's own modules, type-only imports must say `import type`, and the test imports it by relative path with the `.ts` extension. A `.mjs` test is outside `tsconfig.json`'s `include`, so the type checker ignores it.

### Environment rules for this repository

- Work in a git worktree on branch `advisor/005-relay-address-filter`. If your harness already placed you in a worktree of the site, use it. Otherwise run `git -C ~/repos/Katagami-Website worktree add -b advisor/005-relay-address-filter ~/repos/Katagami-Website/.claude/worktrees/advisor-005-relay origin/main` and work there.
- Never edit the main checkout at `~/repos/Katagami-Website`. Never read or commit `.env.local`.
- A fresh worktree has no `node_modules`. Before `pnpm install`, run `df -h /System/Volumes/Data`. If less than 30 GB is free, tell the operator and wait.
- `content/pages/`, `content/site.json` and most of `public/` are generated by tools in the fonts repository. This plan edits none of them and regenerates nothing.
- Stop every server you start by its exact process ID. Never use `pkill` or `killall`.
- Never send test requests to the live site's relay. Every check below runs against your own local server.
- Do not push, deploy or open a pull request.

## Commands you will need

| Purpose | Command | Expected on success |
|---|---|---|
| Install | `pnpm install --frozen-lockfile` | exit 0 |
| Typecheck | `pnpm exec tsc --noEmit --incremental false` | exit 0, no output |
| Tests (after Step 3) | `pnpm test` | `pass 5`, `fail 0` |
| Build | `pnpm build` | exit 0 |

## Scope

**In scope** (the only files you should modify):
- `lib/relay.ts` (create)
- `tests/relay.test.mjs` (create)
- `app/api/fetch/route.ts`
- `package.json` (one new `test` script)
- `README.md` (two rows in the "Files" table)

**Out of scope** (do NOT touch, even though they look related):
- `public/fontify.js`, `public/katagami-apply.js`, `convert-page.html`, `page.html`. The callers do not change.
- `next.config.ts` and `proxy.ts`.
- Rate limits on the relay. They are a Vercel firewall setting and live in no file here.
- Any new dependency, `undici` included. Everything below uses Node's own modules.
- `tsconfig.json`.

## Git workflow

- Branch: `advisor/005-relay-address-filter`
- Two commits, one after Step 3 and one after Step 6. Commit as `Kevin Liu <66856750+Kevin-Liu-01@users.noreply.github.com>`.
- Site commit messages are one declarative sentence that says what is now true, for example "Share previews play the hello film without the stray c". Use `The relay's address rules live in lib/relay.ts and have tests` and then `The relay refuses every address that is not public, connects to the address it checked, and sends CORS for fonts only`.
- Stage by explicit path. Read `git diff --cached --stat` before each commit.
- Do NOT push or open a pull request unless the operator instructed it.

## Steps

### Step 1: Install and confirm the baseline

```bash
pnpm install --frozen-lockfile
pnpm exec tsc --noEmit --incremental false
```

**Verify**: both exit 0, and the typecheck prints nothing.

### Step 2: Create `lib/relay.ts`

Create the file with exactly this content. It was typechecked against this repository and run on Node v24.22.1 when the plan was written.

```ts
/* Which addresses Font-ify's relay may fetch from, and the request that
 * enforces it. The relay fetches addresses a visitor types, so it must reach
 * the public internet only: never this machine, a private network, a
 * link-local service or an address that only wraps one of those.
 *
 * app/api/fetch/route.ts is the only caller. tests/relay.test.mjs tests this
 * file with plain Node, so it imports nothing but Node's own modules.
 */
import { lookup as dnsLookup } from "node:dns";
import { lookup } from "node:dns/promises";
import http from "node:http";
import https from "node:https";
import { BlockList, isIP } from "node:net";
import type { LookupFunction } from "node:net";
import { pipeline } from "node:stream";
import type { Readable } from "node:stream";
import zlib from "node:zlib";

// IPv4 space that is not the public internet: this network, private, shared,
// loopback, link-local, protocol and documentation blocks, the 6to4 relay,
// benchmarking, multicast and everything above it.
const V4: [string, number][] = [["0.0.0.0", 8], ["10.0.0.0", 8], ["100.64.0.0", 10], ["127.0.0.0", 8], ["169.254.0.0", 16],
  ["172.16.0.0", 12], ["192.0.0.0", 24], ["192.0.2.0", 24], ["192.88.99.0", 24], ["192.168.0.0", 16], ["198.18.0.0", 15],
  ["198.51.100.0", 24], ["203.0.113.0", 24], ["224.0.0.0", 3]];
// IPv6 is public only inside 2000::/3, and not in the parts of it that carry
// an IPv4 address (Teredo, 6to4) or are set aside for protocols and documents.
// Mapped, compatible and NAT64 forms, unique-local, site-local, link-local,
// multicast, loopback and the unspecified address all lie outside 2000::/3.
const V6_SPECIAL: [string, number][] = [["2001::", 23], ["2001:db8::", 32], ["2002::", 16], ["3fff::", 20]];

const reserved = new BlockList();
for (const [net, bits] of V4) reserved.addSubnet(net, bits, "ipv4");
for (const [net, bits] of V6_SPECIAL) reserved.addSubnet(net, bits, "ipv6");
const globalUnicast = new BlockList();
globalUnicast.addSubnet("2000::", 3, "ipv6");

/** True for an IP address on the public internet. Anything else, text that is no address included, is false. */
export function publicAddress(ip: string): boolean {
  try {
    const family = isIP(ip);
    if (family === 4) return !reserved.check(ip, "ipv4");
    if (family === 6) return globalUnicast.check(ip, "ipv6") && !reserved.check(ip, "ipv6");
  } catch { /* an address BlockList cannot read is not public */ }
  return false;
}

export type Resolve = (host: string) => Promise<{ address: string }[]>;
const resolveAll: Resolve = (host) => lookup(host, { all: true });

/** The URL when it is http or https on a default port, without credentials, and every address of its host is public. */
export async function publicURL(raw: string, resolve: Resolve = resolveAll): Promise<URL | null> {
  let url: URL;
  try { url = new URL(raw); } catch { return null; }
  if (!/^https?:$/.test(url.protocol) || url.username || url.password) return null;
  if (url.port && url.port !== "80" && url.port !== "443") return null;
  const host = url.hostname.replace(/^\[|\]$/g, "");
  if (host === "localhost" || /\.(localhost|local|internal)$/i.test(host)) return null;
  const addresses = isIP(host) ? [{ address: host }] : await resolve(host).catch(() => []);
  if (!addresses.length || !addresses.every((a) => publicAddress(a.address))) return null;
  return url;
}

/** A lookup for http.request that hands the socket only public addresses, so the address
 *  that was checked is the address the connection uses. */
export function guardedLookup(resolver: typeof dnsLookup = dnsLookup): LookupFunction {
  return (hostname, options, callback) => {
    resolver(hostname, { ...options, all: true }, (error, found) => {
      const list = (found ?? []) as unknown as { address: string; family: number }[];
      if (!error && (!list.length || !list.every((a) => publicAddress(a.address)))) {
        error = Object.assign(new Error(`${hostname} does not resolve to a public address`), { code: "ERELAYREFUSED" });
      }
      if (error) callback(error, "", 0);
      else if (options.all) callback(null, list as never, 0);
      else callback(null, list[0].address, list[0].family);
    });
  };
}

export type Answer = { status: number; headers: http.IncomingHttpHeaders; body: Readable };

/** One GET with no redirects followed. The body is decoded from gzip, deflate or Brotli. */
export function get(url: URL, headers: Record<string, string>, timeoutMs: number, lookupFn: LookupFunction = guardedLookup()): Promise<Answer> {
  return new Promise((resolve, reject) => {
    const request = (url.protocol === "https:" ? https : http).request(url, {
      method: "GET", lookup: lookupFn, signal: AbortSignal.timeout(timeoutMs),
      headers: { ...headers, "accept-encoding": "gzip, deflate, br" },
    }, (response) => {
      const encoding = String(response.headers["content-encoding"] ?? "").toLowerCase();
      const decoder = encoding === "gzip" || encoding === "x-gzip" ? zlib.createGunzip()
        : encoding === "deflate" ? zlib.createInflate() : encoding === "br" ? zlib.createBrotliDecompress() : null;
      // pipeline ends both streams when either one fails or is destroyed, so a refused body frees its socket
      resolve({ status: response.statusCode ?? 0, headers: response.headers, body: decoder ? pipeline(response, decoder, () => {}) : response });
    });
    request.on("error", reject);
    request.end();
  });
}
```

How it closes the two gaps. `publicAddress` no longer lists what is private. It allows an IPv6 address only inside `2000::/3`, the global unicast block, so every wrapped, local or special form is refused without being named. `get` uses `node:http` and `node:https` instead of `fetch`, because they accept a `lookup` function. Node calls `guardedLookup` when it opens the socket, so the address that is checked is the address that is connected to. Node skips `lookup` when the host is already an IP literal, and `publicURL` has checked that literal before `get` runs.

**Verify**: `pnpm exec tsc --noEmit --incremental false` → exit 0, no output

### Step 3: Add the tests and the `test` script

Create `tests/relay.test.mjs` with exactly this content.

```js
// The relay's address rules. Run with: pnpm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { guardedLookup, publicAddress, publicURL } from "../lib/relay.ts";

// what new URL makes of each literal, and whether the relay may fetch it
const LITERALS = [
  ["http://[::ffff:127.0.0.1]/", false],      // IPv4-mapped loopback, which new URL writes as ::ffff:7f00:1
  ["http://[::ffff:10.0.0.1]/", false],       // IPv4-mapped private
  ["http://[::ffff:169.254.169.254]/", false], // IPv4-mapped link-local
  ["http://2130706433/", false],              // 127.0.0.1 as one number
  ["http://0x7f.1/", false],                  // 127.0.0.1 in hex
  ["http://[::1]/", false],                   // loopback
  ["http://[64:ff9b::7f00:1]/", false],       // NAT64
  ["http://[fec0::1]/", false],               // site-local
  ["http://[ff02::1]/", false],               // multicast
  ["http://[::7f00:1]/", false],              // IPv4-compatible
  ["http://[2002:7f00:1::]/", false],         // 6to4
  ["http://[2001:0:7f00:1::]/", false],       // Teredo
  ["http://[fd00::1]/", false],               // unique-local
  ["http://[fe80::1]/", false],               // link-local
  ["http://[::]/", false],                    // unspecified
  ["http://0.0.0.0/", false],
  ["http://100.64.0.1/", false],              // shared address space
  ["http://192.168.1.1/", false],
  ["http://255.255.255.255/", false],
  ["http://93.184.216.34/", true],            // a public IPv4 address
  ["https://[2606:2800:220:1:248:1893:25c8:1946]/", true], // a public IPv6 address
];

test("address literals, as new URL writes them", async () => {
  for (const [raw, allowed] of LITERALS) {
    const url = await publicURL(raw, async () => { throw new Error("a literal needs no lookup"); });
    assert.equal(url !== null, allowed, raw);
  }
});

test("publicAddress refuses text that is no address", () => {
  for (const text of ["", "example.com", "1.2.3", "fe80::1%en0", "::ffff:"]) assert.equal(publicAddress(text), false, text);
});

test("a host is public only when every address it resolves to is public", async () => {
  const to = (...addresses) => async () => addresses.map((address) => ({ address }));
  assert.ok(await publicURL("https://a.example/", to("93.184.216.34")));
  assert.ok(await publicURL("https://a.example/", to("93.184.216.34", "2606:2800:220:1:248:1893:25c8:1946")));
  assert.equal(await publicURL("https://a.example/", to("93.184.216.34", "10.0.0.5")), null);
  assert.equal(await publicURL("https://a.example/", to("::ffff:7f00:1")), null);
  assert.equal(await publicURL("https://a.example/", to()), null);
  assert.equal(await publicURL("https://a.example/", async () => { throw new Error("no such host"); }), null);
});

test("the URL rules that do not depend on the address", async () => {
  const ok = async () => [{ address: "93.184.216.34" }];
  for (const raw of ["ftp://a.example/", "https://user:pass@a.example/", "https://a.example:8443/", "http://localhost/",
    "http://printer.local/", "http://db.internal/", "not a url", ""]) assert.equal(await publicURL(raw, ok), null, raw);
  assert.ok(await publicURL("http://a.example:80/x", ok));
  assert.ok(await publicURL("https://a.example:443/x", ok));
});

test("the connection's own lookup hands over public addresses only", async () => {
  const resolver = (answer) => (_host, _options, callback) => callback(null, answer);
  const ask = (answer, options) => new Promise((resolve) => guardedLookup(resolver(answer))("a.example", options, (error, address, family) => resolve({ error, address, family })));
  const good = [{ address: "93.184.216.34", family: 4 }];
  assert.deepEqual(await ask(good, {}), { error: null, address: "93.184.216.34", family: 4 });
  assert.deepEqual((await ask(good, { all: true })).address, good);
  assert.equal((await ask([{ address: "127.0.0.1", family: 4 }], { all: true })).error.code, "ERELAYREFUSED");
  assert.equal((await ask([...good, { address: "10.0.0.5", family: 4 }], {})).error.code, "ERELAYREFUSED");
  assert.equal((await ask([], {})).error.code, "ERELAYREFUSED");
});
```

In `package.json`, add a `test` script after `start`, so the block reads:

```json
  "scripts": {
    "dev": "next dev -p 3078",
    "build": "next build",
    "start": "next start -p 3078",
    "test": "node --test \"tests/**/*.test.mjs\""
  },
```

If another plan has already added scripts, keep them and add only the `test` line.

**Verify**: `pnpm test 2>&1 | grep -E '^ℹ (tests|pass|fail)'` → `ℹ tests 5`, `ℹ pass 5`, `ℹ fail 0`
**Verify**: `pnpm exec tsc --noEmit --incremental false` → exit 0

Commit now: `git add lib/relay.ts tests/relay.test.mjs package.json`, then the first message from "Git workflow".

### Step 4: Replace `app/api/fetch/route.ts`

Replace the whole file with this content. Lines 1 to 10 and the constants `MAX_BYTES` to `UA` are unchanged from today's file. The changes are the import, the headers, the removal of `privateIP` and `publicURL`, and the body of `GET`.

```ts
/* The converter's fetch relay.
 *
 * A page cannot read another site's HTML, CSS or fonts unless that site
 * allows it (CORS), so /convert asks this function for the bytes. It only
 * fetches; every rewrite happens in the visitor's browser. It refuses
 * private addresses, non-default ports, other content types and bodies
 * over 8 MB, and it never serves HTML as HTML from this origin.
 *
 *   GET /api/fetch?url=https://example.com
 */
import { get, publicURL, type Answer } from "@/lib/relay";

// The address rules and the request need Node's dns, net and http modules, so the relay runs on the Node.js runtime.
export const runtime = "nodejs";

const MAX_BYTES = 8 * 1024 * 1024;
const MAX_HOPS = 5;
const TIMEOUT_MS = 10_000;
const PAGE = /^(text\/html|application\/xhtml\+xml)/i;
const STYLE = /^text\/css/i;
const FONT = /^(font\/|application\/(font-|x-font-|vnd\.ms-fontobject))/i;
const UNTYPED = /^((application|binary)\/octet-stream)?$/i;
const FONT_FILE = /\.(woff2?|ttf|otf|eot)$/i;
const UA = "Mozilla/5.0 (compatible; KatagamiConvert/1.0; +https://katagami.kevinliu.studio/convert)";
const BASE_HEADERS = {
  "content-security-policy": "default-src 'none'; sandbox",
  "x-content-type-options": "nosniff",
};
// A converted page loads its own font files through the relay from a sandboxed preview frame or from a
// downloaded copy, and a font load from another origin needs CORS. Pages and stylesheets are read only
// by this site's own scripts, so they carry no CORS header.
const FONT_HEADERS = { "access-control-allow-origin": "*" };

const fail = (status: number, message: string) => new Response(message, {
  status, headers: { ...BASE_HEADERS, "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" },
});

export async function GET(request: Request) {
  let target = new URL(request.url).searchParams.get("url") || "";
  let response: Answer;
  for (let hop = 0; ; hop++) {
    const url = await publicURL(target);
    if (!url) return fail(400, "That is not a public http or https address.");
    try {
      response = await get(url, { "user-agent": UA, accept: "text/html,text/css,font/woff2,*/*;q=0.8" }, TIMEOUT_MS);
    } catch {
      return fail(502, `Could not reach ${url.host}.`);
    }
    const location = response.status >= 300 && response.status < 400 && response.headers.location;
    if (!location) { target = url.href; break; }
    response.body.destroy();
    if (hop === MAX_HOPS) return fail(508, "That address redirects too many times.");
    target = new URL(location, url).href;
  }
  const host = new URL(target).host;
  const refuse = (status: number, message: string) => { response.body.destroy(); return fail(status, message); };
  if (response.status < 200 || response.status > 299) return refuse(502, `${host} answered ${response.status}.`);

  const type = response.headers["content-type"] || "";
  const font = FONT.test(type) || (UNTYPED.test(type.split(";")[0].trim()) && FONT_FILE.test(new URL(target).pathname));
  const text = PAGE.test(type) || STYLE.test(type);
  if (!text && !font) return refuse(415, `Katagami converts pages, stylesheets and fonts; ${host} sent ${type || "an untyped file"}.`);
  if (Number(response.headers["content-length"]) > MAX_BYTES) return refuse(413, "That file is over 8 MB.");

  const chunks: Uint8Array[] = [];
  let size = 0;
  try {
    for await (const chunk of response.body as AsyncIterable<Uint8Array>) {
      size += chunk.byteLength;
      if (size > MAX_BYTES) return refuse(413, "That file is over 8 MB.");
      chunks.push(chunk);
    }
  } catch {
    return fail(502, `${host} stopped sending.`);
  }
  // pages and stylesheets go back as text/plain so this origin never renders them
  const charset = /charset=[^;]+/i.exec(type)?.[0];
  return new Response(new Blob(chunks as BlobPart[]), {
    headers: {
      ...BASE_HEADERS,
      ...(text ? {} : FONT_HEADERS),
      "content-type": text ? `text/plain${charset ? `; ${charset}` : ""}` : type || "font/woff2",
      "x-source-type": type.split(";")[0].trim(),
      "x-final-url": target,
      "cache-control": "public, max-age=300, s-maxage=3600, stale-while-revalidate=86400",
    },
  });
}
```

**Verify**: `pnpm exec tsc --noEmit --incremental false` → exit 0
**Verify**: `grep -c -E "privateIP|node:dns|node:net|await fetch\(" app/api/fetch/route.ts` → `0`
**Verify**: `grep -c "access-control-allow-origin" app/api/fetch/route.ts` → `1`
**Verify**: `pnpm test 2>&1 | grep -E '^ℹ fail'` → `ℹ fail 0`

### Step 5: Add the two rows to `README.md`

The "Files" table of `README.md` has this row on line 109:

```markdown
| `lib/content.ts` | reads the records |
```

Add these two rows directly after it. They follow the table's own style, a short phrase with no full stop.

```markdown
| `lib/relay.ts` | the relay's address rules and the request that enforces them, so the relay reaches public addresses only |
| `tests/` | tests that plain Node runs with `pnpm test` |
```

**Verify**: this command prints `2`.

```bash
grep -c -E '^\| `(lib/relay\.ts|tests/)` \|' README.md
```

### Step 6: Build, then check the relay on a local server

```bash
pnpm build
node node_modules/next/dist/bin/next start -p 3098 > /dev/null 2>&1 & SERVER=$!
curl --retry 30 --retry-connrefused --retry-delay 1 -s -o /dev/null http://localhost:3098/
R="http://localhost:3098/api/fetch?url="
code() { curl -s -o /dev/null -w '%{http_code}\n' "$1"; }
hdr() { curl -s -o /dev/null -D - "$1" | tr -d '\r' | grep -i -E '^(HTTP/|content-type:|access-control-allow-origin:|x-final-url:)'; }
```

Header names may print with capitals. Read the checks below without regard to case.

Refusals, which need no network:

**Verify**: `code "${R}http://127.0.0.1/"` → `400`
**Verify**: `code "${R}http://%5B::ffff:127.0.0.1%5D/"` → `400`
**Verify**: `code "${R}http://%5B64:ff9b::7f00:1%5D/"` → `400`
**Verify**: `code "${R}https://example.com:8443/"` → `400`

Fetches, which need the network. First run `curl -s -o /dev/null -w '%{http_code}\n' https://example.com/`. If it does not print `200`, this machine has no route out: skip the three checks below and say so in your report.

**Verify**: `hdr "${R}https://example.com/"` → a `200` status line, `content-type: text/plain; charset=utf-8` (the charset may be absent), `x-final-url: https://example.com/`, and no `access-control-allow-origin` line
**Verify**: `hdr "${R}https://katagami.kevinliu.studio/fonts/KatagamiSans.woff2"` → a `200` status line, `content-type: font/woff2` and `access-control-allow-origin: *`
**Verify**: `hdr "${R}http://katagami.kevinliu.studio/"` → a `200` status line and `x-final-url: https://katagami.kevinliu.studio/`, which shows a redirect was followed and its target was checked again

Then stop the server and confirm it is gone:

```bash
kill "$SERVER"
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3098/
```

**Verify**: the last command prints `000`

Commit: `git add app/api/fetch/route.ts README.md`, then the second message from "Git workflow".

## Test plan

- New tests: `tests/relay.test.mjs`, five tests. They cover the 21 address literals as `new URL` writes them (the six that pass today's filter among them), text that is no address, hosts that resolve to several addresses, the URL rules on scheme, credentials, port and local names, and the connection's own lookup in both of the forms Node calls it.
- No existing test serves as a pattern, because the site has none. The file above is the pattern for later tests: `node:test`, `node:assert/strict`, a `.mjs` file under `tests/`, a relative import with the `.ts` extension.
- The route itself is checked by Step 6 against a local production server, because a route handler cannot be imported by plain Node.
- Verification: `pnpm test` → `ℹ tests 5`, `ℹ pass 5`, `ℹ fail 0`.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `pnpm test` exits 0 with `pass 5` and `fail 0`
- [ ] `pnpm exec tsc --noEmit --incremental false` exits 0
- [ ] `pnpm build` exits 0
- [ ] `grep -c -E "privateIP|await fetch\(" app/api/fetch/route.ts` prints `0`
- [ ] The four refusal checks of Step 6 printed `400`
- [ ] `git diff --stat fca0c77..HEAD -- . ':(exclude)pnpm-lock.yaml'` lists only `lib/relay.ts`, `tests/relay.test.mjs`, `app/api/fetch/route.ts`, `package.json` and `README.md` (plus files other landed plans changed)
- [ ] No server started by this plan is still running
- [ ] `plans/README.md` status row updated

## STOP conditions

Stop and report back (do not improvise) if:

- `app/api/fetch/route.ts` does not match the excerpts in "Current state".
- `pnpm test` fails on the files exactly as given. Do not edit the test table to make it pass. Report the failing literal and the Node version (`node -v`).
- `node -v` prints a version below 22.18. Older Node cannot import a `.ts` file from a test.
- The typecheck fails after Step 2 or Step 4 with the code exactly as given.
- A refusal check in Step 6 prints anything but `400`.
- A fetch check in Step 6 fails while `curl https://example.com/` succeeds directly. That means the new request does not behave like the old one.
- You find a caller of `/api/fetch` that reads a page or a stylesheet from another origin. The search `grep -rn "api/fetch" public app components *.html` listed only `public/fontify.js`, a sentence in `convert-page.html` and a comment in `page.html` when this plan was written. A new caller means the CORS decision must be made again.
- The fix seems to need a new dependency or a change outside the in-scope list.

## Maintenance notes

- `lib/relay.ts` must keep importing Node's own modules only. An import of `next`, of `@/` or of a package would break `pnpm test`.
- A public IPv4 address written in IPv4-mapped IPv6 form is now refused. That is intended. No real site publishes such an address.
- If IANA opens global unicast space outside `2000::/3`, add it to `globalUnicast` and add a test line.
- The relay still has no rate limit. A Vercel firewall rule on `/api/fetch` is the place for one, and it is the owner's setting.
- Font responses stay readable by every origin, because converted pages need them. If the preview frames or the download ever stop routing fonts through the relay, the `FONT_HEADERS` line can go.
- A reviewer should read `get` and `guardedLookup` with care, try `/convert` on two or three real sites in a browser before release, and confirm that pages with gzip and Brotli bodies still convert.
- Plan 006 adds a `check` script that runs `pnpm test` among other checks.
