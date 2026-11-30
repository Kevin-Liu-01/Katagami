#!/usr/bin/env python3
"""The npm packages of Katagami's web fonts, from the web fonts tools/build_site.py wrote into the site.

    .venv/bin/python -B tools/npm_package.py [--rev origin/main]

Writes two packages into build/npm, each ready for `npm publish --access public`:

  build/npm/fonts  @katagami/fonts  the five members, each a variable WOFF2 roman and Italic split
                                    by script: katagami.css for all five, sans.css to mono.css for one
  build/npm/cjk    @katagami/cjk    the CJK companions, set by cjk.css under the names of Katagami
                                    Sans, Round, Text and Serif, as the site sets them

The files and the @font-face rules are the site's own (public/fonts and its katagami.css), with the
cache keys taken out of the URLs, so a page that imports the packages draws what the site draws. The
fonts are read from the site checkout at KATAGAMI_SITE (or beside this repository) at the commit
--rev names, HEAD by default, so the checkout's working tree is never touched. The version is the
release's, from VERSION in kerf_build/fontops.py: 1.910 is 1.9.1.
"""

from __future__ import annotations

import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fontTools.ttLib import TTFont  # noqa: E402
from kerf_build.fontops import VERSION  # noqa: E402
from kerf_build.sitepath import ROOT, require_site  # noqa: E402

OUT = ROOT / "build" / "npm"
MEMBERS = ["sans", "round", "text", "serif", "mono"]
REPO_URL = "https://github.com/Kevin-Liu-01/Katagami"
SITE_URL = "https://katagami.kevinliu.studio"


def release(version: tuple[int, int]) -> str:
    """The release a font version names: (1, 910) is 1.9.1 and (1, 800) is 1.8.0."""
    major, minor = version
    return f"{major}.{minor // 100}.{minor % 100 // 10}"


def site_fonts(rev: str) -> tuple[dict[str, bytes], str]:
    """Every WOFF2 in the site's public/fonts at `rev`, by name, and its katagami.css."""
    site = require_site()
    tar = subprocess.run(["git", "-C", str(site), "archive", rev, "public/fonts"],
                         capture_output=True, check=True).stdout
    files, css = {}, None
    with tarfile.open(fileobj=io.BytesIO(tar)) as archive:
        for member in archive.getmembers():
            name = Path(member.name).name
            if member.isfile() and name.endswith(".woff2"):
                files[name] = archive.extractfile(member).read()
            elif name == "katagami.css":
                css = archive.extractfile(member).read().decode()
    if css is None:
        sys.exit(f"The site at {rev} has no public/fonts/katagami.css. Run tools/build_site.py first.")
    return files, css


def faces(css: str) -> list[str]:
    """The @font-face rules of the site's stylesheet, pointing at files/ without cache keys."""
    rules = re.findall(r"@font-face\{[^}]*\}", css)
    return [re.sub(r'url\("([^"?]+)(?:\?v=[0-9a-f]+)?"\)', r'url("files/\1")', rule) for rule in rules]


def source(rule: str) -> str:
    return re.search(r'url\("files/([^"]+)"\)', rule).group(1)


def write_package(path: Path, name: str, version: str, description: str, keywords: list[str],
                  sheets: dict[str, list[str]], files: dict[str, bytes], readme: str) -> None:
    """One package: its stylesheets, the WOFF2 files they name, the licence, a README and package.json."""
    shutil.rmtree(path, ignore_errors=True)
    (path / "files").mkdir(parents=True)
    for sheet, rules in sheets.items():
        head = f"/* {name} {version}: Katagami's web fonts, {SITE_URL} */\n"
        (path / sheet).write_text(head + "\n".join(rules) + "\n")
    for file in sorted({source(rule) for rules in sheets.values() for rule in rules}):
        (path / "files" / file).write_bytes(files[file])
    shutil.copy2(ROOT / "OFL.txt", path / "LICENSE")
    (path / "README.md").write_text(readme)
    main = next(iter(sheets))
    package = {
        "name": name,
        "version": version,
        "description": description,
        "keywords": keywords,
        "homepage": SITE_URL,
        "repository": {"type": "git", "url": f"git+{REPO_URL}.git"},
        "bugs": {"url": f"{REPO_URL}/issues"},
        "license": "OFL-1.1",
        "author": "Kevin Liu",
        "style": main,
        "exports": {".": f"./{main}", **{f"./{sheet}": f"./{sheet}" for sheet in sheets},
                    "./files/*": "./files/*", "./package.json": "./package.json"},
        "sideEffects": ["*.css"],
        "files": ["*.css", "files/", "LICENSE", "README.md"],
    }
    (path / "package.json").write_text(json.dumps(package, indent=2, ensure_ascii=False) + "\n")


FONTS_README = """# Katagami web fonts

[Katagami]({site}) is a free, open-source type family in five members: Katagami Sans, Katagami Round, Katagami Text, Katagami Serif and Katagami Mono. This package holds their web fonts, each member a variable WOFF2 roman and Italic split by script. They are Katagami {version}, the fonts of the [GitHub release]({repo}/releases/tag/v{version}).

## Install

```bash
npm install @katagami/fonts
```

## Use

Import a stylesheet, then name the family in your CSS. Each member is one family split by script, roman and Italic, so a page downloads only the scripts and styles it shows.

```js
import "@katagami/fonts";            // all five members
import "@katagami/fonts/serif.css";  // or one: sans, round, text, serif or mono
```

```css
body {{ font-family: "Katagami Sans", system-ui, sans-serif; }}
article {{ font-family: "Katagami Serif", ui-serif, serif; }}
code {{ font-family: "Katagami Mono", ui-monospace, monospace; }}
.price {{ font-feature-settings: "tnum"; }}
```

Every weight from 100 to 900 is there (Mono from 100 to 700), and `font-style: italic` sets the Italic. Without a bundler, jsDelivr serves the stylesheet:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@katagami/fonts@{version}/katagami.css">
```

Chinese, Japanese and Korean are in [@katagami/cjk](https://www.npmjs.com/package/@katagami/cjk), which sets them under the names of Katagami Sans, Round, Text and Serif.

## Files

| File | What it loads |
|---|---|
| `katagami.css` | all five members |
| `sans.css`, `round.css`, `text.css`, `serif.css` | one member: Latin, Greek and Cyrillic, and {scripts} more scripts, each in its own file |
| `mono.css` | Katagami Mono |
| `files/` | the WOFF2 files the stylesheets name |

The TTF files for installing on a computer are in the [release]({repo}/releases/latest).

## License

The fonts are licensed under the [SIL Open Font License 1.1](LICENSE). Katagami is a modified version of Inter, and its merged scripts come from Noto.
"""

CJK_README = """# Katagami CJK web fonts

The CJK companions of [Katagami]({site}): Katagami CJK SC, TC, JP and KR, as variable WOFF2 romans and Italics. `cjk.css` sets them under the names of Katagami Sans, Round, Text and Serif, so Chinese, Japanese and Korean in those families draw from them and Latin draws from the member. They are Katagami {version}, the fonts of the [GitHub release]({repo}/releases/tag/v{version}).

## Install

```bash
npm install @katagami/fonts @katagami/cjk
```

```js
import "@katagami/fonts";
import "@katagami/cjk";
```

Without a bundler:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@katagami/fonts@{version}/katagami.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@katagami/cjk@{version}/cjk.css">
```

Each face carries a `unicode-range`, so a page downloads a companion only when it shows that language. Simplified and Traditional Chinese share most characters; SC is tried first, and the TC file holds only the characters SC lacks.

## License

The fonts are licensed under the [SIL Open Font License 1.1](LICENSE). The companions are modified versions of IBM Plex Sans TC, JP and KR and of Frex Sans GB, and keep IBM's notice with its Reserved Font Name "Plex"; no Katagami name uses it.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--rev", default="HEAD", help="the site commit to read the web fonts from")
    rev = parser.parse_args().rev
    version = release(VERSION)
    files, css = site_fonts(rev)
    rules = faces(css)
    missing = sorted({source(rule) for rule in rules} - set(files))
    if missing:
        sys.exit(f"katagami.css at {rev} names files public/fonts lacks: {', '.join(missing)}")
    head = TTFont(io.BytesIO(files["KatagamiSans.woff2"]))["head"].fontRevision
    if round(head * 1000) != VERSION[0] * 1000 + VERSION[1]:
        sys.exit(f"The site's fonts at {rev} are version {head:.3f}, not {VERSION[0]}.{VERSION[1]:03d}. "
                 "Run tools/build_site.py for this release first.")
    members = [rule for rule in rules if "CJK" not in source(rule)]
    cjk = [rule for rule in rules if "CJK" in source(rule)]
    scripts = len({source(r) for r in members if '"Katagami Sans"' in r and "-Italic" not in source(r)}) - 1
    sheets = {"katagami.css": members}
    sheets.update({f"{key}.css": [r for r in members if f'"Katagami {key.title()}"' in r] for key in MEMBERS})
    fmt = {"site": SITE_URL, "repo": REPO_URL, "version": version, "scripts": scripts}
    write_package(OUT / "fonts", "@katagami/fonts", version,
                  "Katagami's web fonts: Sans, Round, Text, Serif and Mono as variable WOFF2 romans and Italics, split by script.",
                  ["font", "fonts", "typeface", "variable font", "woff2", "katagami", "sans-serif", "serif", "monospace"],
                  sheets, files, FONTS_README.format(**fmt))
    write_package(OUT / "cjk", "@katagami/cjk", version,
                  "Katagami's CJK companions as variable WOFF2, set under the names of Katagami Sans, Round, Text and Serif.",
                  ["font", "fonts", "typeface", "variable font", "woff2", "katagami", "cjk", "chinese", "japanese", "korean"],
                  {"cjk.css": cjk}, files, CJK_README.format(**fmt))
    for path in (OUT / "fonts", OUT / "cjk"):
        size = sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
        count = sum(1 for p in path.rglob("*") if p.is_file())
        print(f"{path.relative_to(ROOT)}: {json.loads((path / 'package.json').read_text())['name']} {version}, "
              f"{count} files, {size / 1e6:.2f} MB")
    print("Publish each with `npm publish --access public` in its folder, after the owner agrees.")


if __name__ == "__main__":
    main()
