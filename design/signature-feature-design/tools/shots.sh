#!/usr/bin/env bash
# Render a single-file HTML mockup's screens with headless Chrome.
# The mockup must support `?shot=<id>` (render only that screen, full-bleed at 390x844).
# usage: shots.sh MOCKUP.html OUT_DIR id1 id2 ...      ("page" = whole page at 1280 wide, "page-phone" = 400 wide)
# Note: headless Chrome's minimum window width is 500 px; ?shot= pages should not depend on window width < 500.
set -uo pipefail
HTML="$1"; OUT="$2"; shift 2; mkdir -p "$OUT"
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DIR=$(cd "$(dirname "$HTML")" && pwd); LOCAL="$DIR/_local.html"
# Artifact-style files have no <html>/<head>; wrap them so file:// renders like the published page.
if grep -qi "<html" "$HTML"; then cp "$HTML" "$LOCAL"; else
  { printf '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'; cat "$HTML"; printf '</body></html>'; } > "$LOCAL"; fi
for id in "$@"; do
  if [[ "$id" == page* ]]; then
    W=1280; [[ "$id" == page-phone ]] && W=400
    "$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --virtual-time-budget=4000 --window-size=$W,9000 --screenshot="$OUT/$id.png" "file://$LOCAL" >/dev/null 2>&1
  else
    "$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --virtual-time-budget=3000 --window-size=390,844 --screenshot="$OUT/$id.png" "file://$LOCAL?shot=$id" >/dev/null 2>&1
  fi
  echo "$id $( [[ -s $OUT/$id.png ]] && echo ok || echo FAIL)"
done
