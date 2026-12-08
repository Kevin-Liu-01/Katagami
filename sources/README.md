# Sources

This folder holds the editable sources of Katagami Sans: three UFO masters for the roman and three for the Italic, each set with its designspace and its feature files.

| Path | Contents |
|---|---|
| `sans/KatagamiSans.designspace` | the roman's weight axis from 100 to 900, its masters and its nine named instances |
| `sans/KatagamiSans-Thin.ufo`, `KatagamiSans-Regular.ufo`, `KatagamiSans-Black.ufo` | the roman's masters, at weights 100, 400 and 900 |
| `sans-italic/KatagamiSans-Italic.designspace` | the Italic's axis, masters and instances |
| `sans-italic/KatagamiSans-ThinItalic.ufo`, `KatagamiSans-Italic.ufo`, `KatagamiSans-BlackItalic.ufo` | the Italic's masters |
| `sans/features`, `sans-italic/features` | the OpenType feature files that each master's `features.fea` includes: Inter's, with Katagami's changes |

## How they relate to the build

The masters are written by `tools/build_sans.py`, and the fonts are compiled from them. `tools/build_sans.py sans` takes Inter's Thin, Regular and Black masters at the commit `tools/build.sh` pins and runs them through Katagami Sans's transforms in `tools/`. `tools/build.sh sans` runs every step in one command:

1. `tools/build_sans.py sans` and `tools/build_sans.py sans --italic` write the masters into this folder.
2. fontmake compiles each designspace into a variable font in `build/`, the Latin, Greek and Cyrillic core, and the build copies each core to `fonts/googlefonts/` for Google Fonts.
3. `tools/build_world.py sans` merges the 28 scripts from Noto into the core and writes the fonts into `fonts/sans/`.
4. `tools/finish.py sans` sets the names, STAT, style bits, version, line metrics and the gasp and prep tables of the fonts in `fonts/sans/`, and `tools/finish.py sans --googlefonts` of the cores in `fonts/googlefonts/`.

Every build of Katagami Sans writes this folder again, and a release commits it with the fonts. So the masters here are the ones the fonts in `fonts/sans/` and `fonts/googlefonts/` were compiled from. Each master's `fontinfo.plist` carries the fonts' version, and `tools/check.py` checks that the two agree.

Katagami Sans is developed in the scripts. A change made to a master in a font editor lasts until the next run of `tools/build_sans.py sans`, so carry it into the scripts to keep it. Steps 2 to 4 alone compile the masters as they stand:

```bash
.venv/bin/fontmake -m sources/sans/KatagamiSans.designspace -o variable \
  --output-path 'build/sans/KatagamiSans-core[wght].ttf' --flatten-components
.venv/bin/fontmake -m sources/sans-italic/KatagamiSans-Italic.designspace -o variable \
  --output-path 'build/sans-italic/KatagamiSans-Italic-core[wght].ttf' --flatten-components
cp 'build/sans/KatagamiSans-core[wght].ttf' 'fonts/googlefonts/KatagamiSans[wght].ttf'
cp 'build/sans-italic/KatagamiSans-Italic-core[wght].ttf' 'fonts/googlefonts/KatagamiSans-Italic[wght].ttf'
.venv/bin/python tools/build_world.py sans
.venv/bin/python tools/build_world.py sans --italic
.venv/bin/python tools/finish.py sans
.venv/bin/python tools/finish.py sans --googlefonts
```

The two fontmake runs, the copies and the last command write Katagami Sans for Google Fonts in a few minutes, without Noto.

`tools/build_world.py` needs Noto's fonts in `vendor/noto`, which `tools/build.sh fetch` downloads and checks.

Katagami Round, Text and Serif are built by the same scripts, and Katagami Mono is fitted from these masters. Their own masters stay in `build/`, which git ignores. A proportional member's masters are written here when this folder holds a folder named for it (`masters_dir` in `tools/kerf_build/fontops.py`).

## License

The masters are a modified version of Inter's sources by Rasmus Andersson, and the feature files are Inter's with Katagami's changes. Both are under the SIL Open Font License 1.1, in [`OFL.txt`](../OFL.txt) at the top of this repository.
