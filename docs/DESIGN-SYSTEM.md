# Termitech design system

The visual and verbal rules behind the website. Tokens live in `src/styles/tokens.css`; this document explains
how to use them. Screenshots of the finished pages are in `docs/screenshots/`.

---

## 1. Concept — "The field guide"

Termitech's edge is expertise: knowing exactly what is in a building before treating it. The site expresses
that as an **entomologist's field guide**: specimen plates on graph paper, numbered identification marks and
technical cross-sections, set in a calm, precise layout that carries the red and white of the printed
company profile. Headings do the work; there are no decorative labels or catalogue numbers above them.

- **Precise, not clinical.** Hairlines instead of shadows, generous space, one accent colour.
- **Educational, not alarming.** Pests are drawn as clean line studies, never photographed or dramatised.
- **Inspect first.** The home hero lets visitors "inspect" a sound-looking timber panel and find the termite
  galleries beneath it — the brand promise, as an interaction.

---

## 2. Logo

- Use only the official master file: `src/assets/brand/termitech-logo-red.png`. Never redraw, recolour,
  re-space, outline or stretch it. The build resizes it and serves AVIF/WebP/PNG automatically (`Logo.astro`).
- Place it on light surfaces only (`--paper`, `--paper-2`, `--white`). The site never places it on red or dark bands.
- **Clear space:** at least the height of the red bar above the wordmark, on every side.
- **Minimum width:** 132 px on screen (the Arabic name and "Pest Control L.L.C" remain legible).
- **Favicon / app icon:** a crop of the same artwork (the bar and the italic "T"), on white.

---

## 3. Colour

| Token | Hex | Use | Contrast |
|---|---|---|---|
| `--red` | `#CE1619` | Brand red, sampled from the logo. Primary buttons, numbered markers, icons, accents, small text on light | 5.1:1 on paper |
| `--red-deep` | `#A80F13` | Hover/pressed, error text | 6.9:1 on paper |
| `--red-tint` | `#FBECEB` | Safety notes, error surfaces | — |
| `--red-on-night` | `#F2564F` | Small red text on dark bands only | 5.4:1 on night |
| `--ink` | `#17140F` | Text, dark buttons, plate frames | 16.6:1 on paper |
| `--ink-2` | `#4A453E` | Secondary text | 8.5:1 on paper |
| `--ink-3` | `#6E685F` | Captions, field names, table keys | 5.0:1 on paper |
| `--paper` | `#F6F3EE` | Page background (warm off-white) | — |
| `--paper-2` | `#EEE9E0` | Alternate bands, footer, illustration tint | — |
| `--white` | `#FFFFFF` | Raised surfaces: plates, cards, inputs | — |
| `--line` / `--line-strong` | `#DDD6CA` / `#C4BBAB` | Hairlines / field borders | — |
| `--night` | `#17140F` | Dark bands (termite specialism, CTA) | — |

Rules: one red accent per view region; red is never used for large text blocks; status is never conveyed
by colour alone (icons + text).

---

## 4. Typography

| Role | Family | Notes |
|---|---|---|
| Latin text and headings | **IBM Plex Sans** (variable 100–700) | Headings 600, tracking −0.022 em; body 400 |
| Arabic | **IBM Plex Sans Arabic** (400, 500, 600) | Designed as Plex's Arabic counterpart, so both scripts share proportions |
| Big figures (the 404 number) | Plex Sans 700 *italic* | Echoes the italic, heavy TERMITECH wordmark |

There is no third typeface and no uppercase "label" style. Small supporting text uses `.caption` (Plex Sans,
`--step--1`, `--ink-3`) and never sits above a heading.

**Scale** (fluid, 360 → 1440 px): `--step-6` display (44→94 px) · `--step-5` h1 · `--step-4` h2 · `--step-3` ·
`--step-2` h3 · `--step-1` lead / h4 · `--step-0` body (16→18 px) · `--step--1` small and captions.
Headings use `text-wrap: balance`, sentence case and **no full stop**; paragraphs use `text-wrap: pretty`.

**Arabic rules** (applied automatically through `:root:lang(ar)`): no letter-spacing and no uppercase
transforms; body line-height 1.9, headings 1.4; body size ×1.06.

**Numbers:** Western digits in both languages (UAE digital convention). No prices are ever shown — enquiries
lead to a quote.
Tabular figures in tables. Phone numbers use non-breaking spaces and sit inside `<bdi>` so they never wrap or
reverse in Arabic text.

---

## 5. Layout

- Container: `.wrap` — max 1312 px content, fluid gutters `--gutter` (20 → 48 px).
- Vertical rhythm: sections use `--section` (64 → 128 px). Spacing tokens `--space-3xs` … `--space-3xl`.
- Splits: text/visual at 1.25 : 1 (page heads), 1.1 : 0.9 (home hero), 0.8 : 1.2 (diagram rows).
- Surfaces are separated by **hairlines** (`--hairline`, `1px solid var(--line)`) and a 1 px ink rule above
  each list or table. No drop shadows except the hero lens.
- Corners: `--radius` 3 px (buttons, inputs). Chips are fully rounded. Plates and cards are square.
- Breakpoints (content-led): 30, 40, 48, 56, 60, 64, 80, 90 rem.

---

## 6. Brand motifs

| Motif | Where | Built from |
|---|---|---|
| **Slant** — the −12° angle of the wordmark (`--slant`) | Active nav underline, the CTA-band drawing | The italic TERMITECH wordmark |
| **Plate** — white sheet, 22 px graph paper, registration corners, ink caption rule with the Latin name | Pest guide, service pages, home | Natural-history plates |
| **Numbered marker** — red circle with a white numeral (`.mk-n` in HTML, `.mk` in drawings) | Identification marks and diagram legends only. Process steps use a plain outlined numeral (`.step-n`) | Field-guide keys: one visual language for "look here" and "do this next" |

---

## 7. Components

| Component | File | Notes |
|---|---|---|
| Header | `components/Header.astro` | Sticky, translucent paper. Desktop nav ≥ 64 rem; below that, a full-screen **native popover** menu (no JS; Esc closes) whose links arrive in quick succession. Phone shown ≥ 90 rem. |
| Mobile action bar | `components/MobileBar.astro` | < 48 rem: Call · WhatsApp · Get a quote (red). Respects the iOS safe area. |
| Buttons | `.btn`, `.btn--dark`, `.btn--ghost`, `.btn--sm`, `.btn--block` | 48 px min height. Primary = red (request a quote / submit); dark or ghost = WhatsApp and secondary actions. Never slanted. |
| Pressable surfaces | `.tap`, `.tap--wide` | Cards, list rows, chips: scale down on press, spring back on release (see §9). |
| Text link | `.link-arrow` | Underline grows on hover; arrow nudges in reading direction. |
| Section head | `components/SectionHead.astro` | h2 and optional lead; `split` puts the lead beside the heading on wide screens. |
| Page head | `components/PageHead.astro` | h1, lead, actions slot, optional aside (plate, record card). Text-only heads put the lead beside the title on wide screens. |
| Sub-navigation | `components/SubNav.astro` | Detail pages: a slim bar under the header with the link back to the list (no labels above headings). |
| Service index | `components/ServiceIndex.astro` | Editorial list: icon · name · one-line summary · arrow. Rows are shared-element transition sources. |
| Plate | `components/Plate.astro` | Specimen on graph paper; `markers`, `size`, caption with Latin name; `vt="card"` / `vt="hero"` for page transitions. |
| Diagram | `components/Diagram.astro` | Termite treatment cross-sections with bilingual numbered legends. |
| Inspection lens | `components/InspectionLens.astro` + `scripts/lens.ts` | Hero. Magnifies what lies beneath 1.6×; reports activity when a colony shows anywhere in the lens. Pointer-following lens (mouse), tap-to-inspect (touch), 30 s idle drift, static without JS or with reduced motion. |
| FAQ | `components/FaqList.astro` | Native `<details>` grouped with `name` (one open at a time); opens smoothly where supported; plus turns to ×. |
| CTA band | `components/CtaBand.astro` | Dark band closing most pages, termite drawn in negative at the slant angle. |
| Contact form | `components/ContactForm.astro` + `scripts/contact-form.ts` | Segmented enquiry type (Home / Business / Construction project; company field appears for the last two), labelled fields, inline bilingual errors. One primary action, **Request a quote** (sent by email via Web3Forms), with **Send on WhatsApp** as the alternative. |
| Footer | `components/Footer.astro` | Logo, licence line, services, company, contact, tagline, legal, language. |
| Icons | `components/Icon.astro`, `components/icons.ts` | 24 × 24 grid, 1.5 px stroke, round caps — 41 drawn for the site, plus the WhatsApp glyph. |

---

## 8. Illustration system

**Specimens** — `src/assets/specimens/*.svg` (termite, cockroach, ant, bed bug, mosquito, house fly, wasp,
rat, snake, gecko, pigeon). Style: natural-history engraving drawn with technical precision.

- 240 × 240 view box. Insects in strict dorsal view with a slightly natural pose; rat and pigeon in side view.
  Each subject fills about 77 % of the square so the set has even visual weight.
- Light from the top left. Silhouettes 1.3–1.5, internal structure 0.7–0.9, hatching and texture 0.35–0.45
  (view-box units). Legs and antennae are tapered solid shapes with real segments, joints and claws. Tone
  comes from hatching that follows each body part plus cast-shadow hatching under overlaps. There is no grey
  fill and no gradient.
- Colours come from **classes**, so one drawing serves light and dark bands:

  | Class | Meaning | CSS variable (default) |
  |---|---|---|
  | `sb` | body fill + outline | `--sp-body` (white), `--sp-line` (ink) |
  | `st` | tinted part (head, abdomen) | `--sp-tint` (paper-2) |
  | `sf` | solid ink (legs, antennae) | `--sp-line` |
  | `sk` | ink line | `--sp-line` |
  | `sd` / `sdf` | hatching, texture / detail fill | `--sp-detail` (ink-3) |
  | `sw` | cuts between leg segments | `--sp-bg` (sheet colour) |
  | `mk` | identification marker group `<g class="mk" data-n="1">` | red, hidden with `markers={false}` |

  Example: the dark termite on the home page sets `--sp-body: var(--night); --sp-line: var(--on-night)`.
- Markers are numbered 1, 2 and so on. Each one points at the feature with the same number in that pest's `id`
  list in `src/data/pests.ts`; keep the order and meaning in step. On a guide entry, hovering or tapping a
  feature in the list enlarges its marker (`data-n`).
- Files are inlined many times per page under a hash-based CSP, so they contain **no ids, `<style>`, clip
  paths, masks, gradients or `<use>`**. Keep each one under about 22 KB after SVGO.
- **Source:** the drawings are generated from Python in `tools/illustrations/` (see its README). To add a
  specimen, draw it there, minify, copy it into `src/assets/specimens/` and register it in `src/data/specimens.ts`.

**Diagrams** — `src/assets/diagrams/`: two isometric cutaways in the same line style, `pre-construction-3d.svg` (soil treated at each stage of construction; Business and termite control pages) and `post-construction-3d.svg` (drill-and-inject treatment of a finished building; termite control page). The home page shows both as thumbnails with their numbered markers hidden. Termites are drawn in the plane of the cut soil at about a quarter of the footing depth. Source: `tools/illustrations/iso_pre.py`, `iso_post.py`.
drill-and-inject (4 points). Hatched red = treated soil; stipple = soil; dashed = future structure.

**Hero** — `src/assets/hero/surface.svg` (sound timber) and `beneath.svg` (galleries + termites). Both are
600 × 680 and must stay aligned. The activity clusters used by the lens readout are listed in
`InspectionLens.astro` (`CLUSTERS`, in illustration coordinates).

**Photography** — none is used. If photography is added later: real Termitech teams and equipment only, natural
light, no stock "exterminator" imagery, no photos of pests.

---

## 9. Motion

Motion answers a tap or a click; nothing animates on its own except the hero lens drift. Rules live in
`src/styles/motion.css`, tokens in `tokens.css`.

| Moment | Behaviour | Timing |
|---|---|---|
| Press (buttons, cards, rows, chips) | Scale to 0.97 (0.985 for wide surfaces) the instant it is pressed; spring back on release | 70 ms down · 220 ms `--ease-spring` up |
| Page change | Old page fades out; new page fades in and rises 10 px. Header and mobile bar stay put | 120 ms out · 280 ms in |
| Pest card → guide entry | The plate grows from the card into the entry; the name travels into the heading. Reverses on the way back | 340 ms `--ease-out` |
| Service row → service page | The service name travels into the page title | 320 ms |
| Mobile menu | Sheet drops 12 px into place; links follow 25 ms apart | 180–260 ms |
| FAQ | Answer opens to its height; plus rotates to × | 220 ms |
| Form | Invalid fields shake once; messages rise in; email button shows a spinner; success panel rises with a tick | 220–420 ms |
| Pest entry | Hover or tap an identification point and its marker grows on the drawing while the others fade back | 220 ms |

- Shared elements are named on demand by `src/scripts/transitions.ts` (only the link that was followed), using
  the `pageswap` / `pagereveal` events. Without support, pages simply cross-fade or load normally.
- `prefers-reduced-motion: reduce` switches off page transitions, press scaling, the lens drift and all other
  animation.

---

## 10. Right-to-left (Arabic)

- `<html lang="ar" dir="rtl">`. All layout uses **logical properties** (`margin-inline-start`, `inset-inline-end`,
  `border-block-start`…), so components mirror automatically.
- Directional icons carry `.flip-rtl` (arrows). Illustrations, the logo and the hero are **never mirrored**.
- Language links carry `lang` and `hreflang` (`English` on Arabic pages, `العربية` on English pages).
- Keep numbers, phone numbers, emails and Latin names inside `<bdi>` / `lang="la"` where they sit in Arabic text.

---

## 11. Accessibility checklist (WCAG 2.2 AA)

- Text contrast ≥ 4.5:1 (tokens above); focus ring 2 px red with 3 px offset (paper on dark bands).
- Every page: skip link, one `h1`, landmarks with unique labels. Detail pages have a visible link back to their
  list (breadcrumb structured data is kept for search engines).
- Touch targets ≥ 44 px; inputs ≥ 16 px text (prevents iOS zoom).
- Decorative SVGs are `aria-hidden`; informative ones have `role="img"` and a language-specific `aria-label`.
- Forms: visible labels, required fields validated inline, errors linked with `aria-describedby`, status in a live region.
- Automated check: axe-core, 0 violations on all 63 pages at release.

---

## 12. Voice and writing

- **Professional, calm, concise.** One idea per paragraph; most paragraphs under 40 words.
- Lead with what the visitor gets; support with how Termitech does it. No hype, no exclamation marks, no fear tactics.
- British English spelling (programme, recognised, organisation). Sentence case for headings, buttons, navigation
  and service names; no full stop at the end of a heading.
- Write like a person: short sentences, concrete facts, one dash per paragraph at most. Avoid filler and stock
  phrases (seamless, peace of mind, tailored solutions, one-size-fits-all, state-of-the-art, rest assured).
- No small labels, numbers or slogans above headings. If a heading needs a label to make sense, rewrite the heading.
- Say it once. Don't repeat a fact elsewhere on the same page, and don't put it in a label box ("Specialism: …")
  when a sentence can say it. Lists run as long as the content needs. Don't pad a list to three, and don't use
  stat strips or rows of ticked claims.
- Claims stay within the company's own materials (2025 profile and presentation). Treatment safety is described
  as "municipality-approved products, applied to required safety standards" — never "non-toxic" or "100%".
- Arabic is written as Modern Standard Arabic for a professional UAE audience — natural phrasing, not word-for-word translation.
- Button verbs: *Request a quote* / *اطلب عرض سعر*, *WhatsApp us* / *راسلنا عبر واتساب*, *Request a proposal* / *اطلب عرضاً*.
- **No prices, rates or amounts anywhere** — the customer always asks for a quote. Don't say on the site that prices are not published; just invite the quote.
