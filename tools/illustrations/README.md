# Illustration source

Every drawing on the site is generated here: the 11 specimen plates, the two termite-treatment diagrams and
the two layers of the home-page hero. The SVG files in `src/assets/` are the build output. They are committed,
so you only need this folder to change or add a drawing.

## Run

```bash
pip install -r requirements.txt     # shapely (Python 3.10+)
./build.sh                          # regenerates everything into ../../src/assets
./build.sh /tmp/check               # or write to another folder first and compare
```

Node is needed for SVGO (`npx` fetches SVGO 4). A full run takes about 20 seconds and reproduces the committed
files exactly.

## Files

| File | Produces |
|---|---|
| `lib.py` | Drawing kit: tapered limbs, contour hatching, segment lines, eye texture, markers, SVG output |
| `specimens.py` | One function per specimen (`SPECIMENS`); `main.py` writes them to `out/` |
| `mini.py` | The small termite worker shared by the diagrams and the hero |
| `geo.py` | Curve helpers for the hero drawing |
| `iso_pre.py` | Pre-construction treatment as an isometric cutaway (`pre-construction-3d.svg`: Business and termite control pages) |
| `iso_post.py` | Drill-and-inject treatment of an existing building, same style (`post-construction-3d.svg`: termite control page) |
| `hero.py`, `hero_termites.py` | Hero timber surface and galleries; places the drawn termites in the galleries |
| `svgo.config.mjs` | Minification settings (ids, classes and `data-n` are kept) |

## Rules for drawings

- Colour comes only from the theme classes (`sb`, `st`, `sf`, `sk`, `sd`, `sdf`, `sw`) so one file works on
  light and dark bands. See `docs/DESIGN-SYSTEM.md` §8.
- Specimens: 240 × 240 view box, subject filling about 77 % of the square, no ids, `<style>`, clip paths,
  masks, gradients or `<use>` (they are inlined many times per page). Keep each file under about 22 KB.
- Identification markers are `<g class="mk" data-n="1">`. Their numbers must match, in order, the `id` list
  for that pest in `src/data/pests.ts`.
- The hero's activity areas must stay in step with `CLUSTERS` in `src/components/InspectionLens.astro`.

## Adding a specimen

1. Write a function in `specimens.py` and add it to `SPECIMENS`.
2. Run `./build.sh` and check the drawing at 150 px and 560 px, on white and on the dark band.
3. Import the new file in `src/data/specimens.ts` and reference it from `src/data/pests.ts`.
