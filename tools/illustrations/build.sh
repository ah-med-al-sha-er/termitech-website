#!/usr/bin/env bash
# Regenerate every illustration and write it into the site.
#   ./build.sh            → writes into ../../src/assets (this repository)
#   ./build.sh /some/dir  → writes into /some/dir/src/assets (to compare before replacing)
# Needs: Python 3.10+ with shapely (pip install -r requirements.txt) and Node (npx downloads SVGO 4).
set -euo pipefail
cd "$(dirname "$0")"
DEST="${1:-../..}/src/assets"
SVGO=(npx --yes svgo@4 --config svgo.config.mjs)
rm -rf out && mkdir -p out/out out/min out/hero "$DEST/specimens" "$DEST/diagrams" "$DEST/hero"

# 1. Specimen plates (240 × 240)
python3 main.py > /dev/null
declare -A SITE=([bedbug]=bed-bug [fly]=house-fly)
for f in out/*.svg; do
  n=$(basename "$f" .svg); site="${SITE[$n]:-$n}"
  "${SVGO[@]}" "$f" -o "$DEST/specimens/$site.svg" > /dev/null
done

# 2. Construction diagrams: base drawing, then the small termite worker swapped into its <symbol>

# 3. Hero: sound timber surface, and the galleries beneath with drawn termites
(cd out && python3 ../hero.py > /dev/null)
"${SVGO[@]}" out/out/hero-surface.svg -o "$DEST/hero/surface.svg" > /dev/null
"${SVGO[@]}" out/out/hero-beneath.svg -o out/hero/beneath.base.svg > /dev/null
python3 hero_termites.py out/hero/beneath.base.svg "$DEST/hero/beneath.svg" > /dev/null
rm -f "$DEST"/hero/*.raw.svg

# 4. Site conventions: no <title> (components add a localised aria-label), diagrams carry class="diagram"
python3 - "$DEST" <<'PY2'
import pathlib, re, sys
dest = pathlib.Path(sys.argv[1])
for f in [*dest.glob('diagrams/*.svg'), *dest.glob('hero/*.svg')]:
    s = re.sub(r'<title>.*?</title>', '', f.read_text(), count=1)
    if f.parent.name == 'diagrams' and 'class="diagram"' not in s[: s.index('>')]:
        s = s.replace(' viewBox=', ' class="diagram" viewBox=', 1)
    f.write_text(s)
PY2

# 5. Pre-construction treatment as an isometric cutaway (Business page); written with class="diagram" and no <title>
for d in pre post; do
  (cd out && python3 "../iso_$d.py" > /dev/null)
  "${SVGO[@]}" "out/out/$d-construction-3d.svg" -o "$DEST/diagrams/$d-construction-3d.svg" > /dev/null
done
echo "Illustrations written to $DEST"
