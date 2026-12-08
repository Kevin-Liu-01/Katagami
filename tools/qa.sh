#!/usr/bin/env bash
# Run fontbakery's Google Fonts profile on the built members, one member at a time.
# Usage: tools/qa.sh [sans|round|text|serif|mono|all|cjksc|cjktc|cjkjp|cjkkr|cjk|googlefonts] [fontbakery options, such as -c checkid or -F]
# A member's roman and Italic are copied to build/qa/fonts/katagami<member>/, the directory
# name Google Fonts uses (fonts/sans and fonts/text lose their last word in fontbakery's
# sibling-family lookup), with the member's article and license from docs/google-fonts beside
# them where they exist, so fontbakery also runs its license and article checks.
# googlefonts checks the files Google Fonts takes instead: for each member with a METADATA.pb in
# docs/google-fonts, its roman and Italic in fonts/googlefonts, without the merged scripts, staged in
# build/qa/googlefonts/katagami<member>/ with the article, the license and the METADATA.pb, which
# names those files, so fontbakery also runs its METADATA checks. A member's own run leaves it out.
# The report is build/qa/<member>.md and the console log build/qa/<member>.log, and
# build/qa/googlefonts-<member>.* for googlefonts.
# A CJK companion's roman and Italic are checked together as katagamicjk<region>. FONTS=dir checks dir/<member>/*.ttf
# (dir/googlefonts/ for googlefonts) instead of fonts/<member>/*.ttf (copies kept elsewhere).
set -uo pipefail
cd "$(dirname "$0")/.."
which="${1:-all}"
shift $(( $# > 0 ? 1 : 0 ))
gf=
members=(sans round text serif mono)
[[ "$which" == cjk ]] && members=(cjksc cjktc cjkjp cjkkr)
if [[ "$which" == googlefonts ]]; then
  gf=googlefonts
  members=()
  for key in sans round text serif mono; do
    [[ -f "docs/google-fonts/katagami$key/METADATA.pb" ]] && members+=("$key")
  done
fi
[[ "$which" == all || "$which" == cjk || -n "$gf" ]] || members=("$which")

status=0
for key in ${members[@]+"${members[@]}"}; do
  report="build/qa/${gf:+googlefonts-}$key"
  stage="build/qa/${gf:-fonts}/katagami$key"
  rm -rf "$stage"
  mkdir -p "$stage"
  case "$key" in
    cjk??) cp "${FONTS:-fonts}/cjk/KatagamiCJK$(tr a-z A-Z <<< "${key#cjk}")"{,-Italic}"[wght].ttf" "$stage/" ;;
    *) if [[ -n "$gf" ]]; then
         cp "${FONTS:-fonts}/googlefonts/Katagami$(tr a-z A-Z <<< "${key:0:1}")${key:1}"{,-Italic}"[wght].ttf" "$stage/"
       else
         cp "${FONTS:-fonts}/$key"/*.ttf "$stage/"
       fi ;;
  esac
  package="docs/google-fonts/katagami$key"
  for part in article OFL.txt ${gf:+METADATA.pb}; do
    [[ -e "$package/$part" ]] && cp -R "$package/$part" "$stage/"
  done
  echo "$key: fontbakery check-googlefonts on $stage"
  .venv/bin/fontbakery check-googlefonts -l WARN --ghmarkdown "$report.md" "$@" "$stage"/*.ttf \
    > "$report.log" 2>&1 || status=$?
  grep -A7 '^Total:' "$report.log" | tr -s ' \n' ' ' || true
  echo
  echo "$key: $report.md"
done
exit "$status"
