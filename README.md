# Termitech Pest Control — website

Bilingual (English / Arabic) website for **Termitech Pest Control L.L.C**, built as a static site with
[Astro 7](https://astro.build) and hosted on **GitHub Pages** at `https://termitech.ae`.

| | |
|---|---|
| **Pages** | 63 generated pages (31 English + 31 Arabic + a bilingual 404) |
| **Languages** | English at `/`, Arabic (right-to-left) at `/ar/` |
| **Runtime JavaScript** | Under 4 KB per page (minified, vanilla TypeScript): contact form + hero interaction. No frameworks, no trackers, no cookies. |
| **Security** | Hash-based Content-Security-Policy on every page, no third-party scripts, self-hosted fonts, pinned CI actions, Dependabot |
| **Quality (local test)** | Lighthouse 97–100 on all four categories · 0 axe-core (WCAG 2.2 AA) violations · 0 HTML validation errors · 0 broken links |

> **Engineers start here:** [`docs/HANDOFF.md`](docs/HANDOFF.md) — launch checklist, GitHub Pages, DNS, forms and security.
> **Designers / content editors:** [`docs/DESIGN-SYSTEM.md`](docs/DESIGN-SYSTEM.md) and the *Editing content* section below.
> **AI agents and quote requests:** [`docs/AGENTS.md`](docs/AGENTS.md) — WebMCP, the agent endpoint, `llms.txt` and `robots.txt`.

![Home page — desktop](docs/screenshots/desktop-home-en.webp)

---

## Quick start

Requirements: **Node.js 22.23+** (CI uses Node 24 — see `.nvmrc`).

```bash
npm ci            # install exact dependency versions from package-lock.json
npm run dev       # http://localhost:4321 — live reload (CSP is not applied in dev mode)
npm run build     # type-check (astro check) + production build into dist/
npm run preview   # serve dist/ locally, with the production CSP
```

Deployment is automatic: every push to `main` runs `.github/workflows/deploy.yml`, which builds the
site and publishes it to GitHub Pages. Pull requests are type-checked and built by `check.yml`.

---

## Sitemap

| English | Arabic | Notes |
|---|---|---|
| `/` | `/ar/` | Home — hero inspection lens, services index, termite specialism, process, audiences, guide teaser |
| `/services/` | `/ar/services/` | All services, how quotes work, ways to work with us |
| `/services/<slug>/` ×10 | `/ar/services/<slug>/` | Method, signs, preparation, FAQ, related services, quote request. Termite page includes two technical diagrams |
| `/business/` | `/ar/business/` | Sectors, commercial programmes, contractors & developers, proposal form |
| `/guide/` | `/ar/guide/` | Pest guide: 11 specimen plates, prevention basics, treatment safety |
| `/guide/<slug>/` ×11 | `/ar/guide/<slug>/` | Identification (numbered markers), signs, risk, prevention, linked service |
| `/about/` | `/ar/about/` | Short company story and how we work |
| `/faq/` | `/ar/faq/` | Grouped FAQ (with FAQPage structured data) |
| `/contact/` | `/ar/contact/` | Enquiry form (WhatsApp **or** email), direct lines, office |
| `/contact/thanks/` | `/ar/contact/thanks/` | Fallback confirmation for visitors without JavaScript (not indexed) |
| `/privacy/`, `/terms/` | `/ar/privacy/`, `/ar/terms/` | Plain-language templates — **legal review required before launch** |
| `/404.html` | — | Bilingual "page not found" |

Service slugs: `termite-control`, `general-pest-control`, `bed-bug-treatment`, `flying-insect-control`,
`rodent-control`, `snake-lizard-control`, `bee-wasp-removal`, `bird-control`, `stray-cat-control`, `cleaning-disinfection`.
Guide slugs: `termites`, `cockroaches`, `ants`, `bed-bugs`, `mosquitoes`, `flies`, `rodents`, `bees-wasps`, `snakes`, `lizards`, `pigeons`.

---

## Project structure

```
├── .github/
│   ├── workflows/deploy.yml     Build + deploy to GitHub Pages (push to main)
│   ├── workflows/check.yml      Type-check, audit and build every pull request
│   └── dependabot.yml           Weekly npm / monthly Actions updates
├── docs/
│   ├── HANDOFF.md               ← engineer guide: launch, DNS, forms, security, maintenance
│   ├── DESIGN-SYSTEM.md         ← brand, tokens, components, illustration and RTL rules
│   └── screenshots/             Reference screenshots (desktop + mobile, EN + AR)
├── public/                      Copied as-is to the site root
│   ├── fonts/                   Self-hosted IBM Plex (Sans, Sans Arabic) + OFL licence
│   ├── og/                      Social share images (EN / AR, 1200×630)
│   ├── .well-known/security.txt Security contact (renew "Expires" yearly)
│   ├── favicon.ico, icon-*.png, apple-touch-icon.png, site.webmanifest
│   ├── robots.txt, CNAME, .nojekyll
├── src/
│   ├── config/site.ts           ★ Contact details, feature flags, form provider — single source of truth
│   ├── i18n/index.ts            Languages, URL helper, shared interface text (EN + AR)
│   ├── data/                    ★ Content: services.ts, pests.ts, faq.ts, clients.ts, specimens.ts
│   ├── views/                   One file per page template; page copy (EN + AR) sits at the top of each
│   ├── pages/                   Thin route files (English) and pages/ar/ (Arabic) that render the views
│   ├── components/              Header, Footer, ContactForm, InspectionLens, Plate, Diagram, Icon, …
│   ├── scripts/                 contact-form.ts, lens.ts, transitions.ts (the only client-side code)
│   ├── styles/                  tokens.css (design tokens), base.css, motion.css, fonts.css
│   └── assets/                  Official logo (as supplied), specimen illustrations, diagrams, hero art
├── tools/illustrations/         Python source that generates every illustration (see its README)
├── astro.config.ts              Site URL, i18n, sitemap, Content-Security-Policy
└── package.json
```

---

## Editing content

All text exists in both languages side by side, so translations never drift apart.

| To change… | Edit |
|---|---|
| Phone numbers, emails, WhatsApp number, address link | `src/config/site.ts` → `CONTACT` |
| A service (text, method steps, preparation, safety note, FAQ) | `src/data/services.ts` |
| A pest guide entry | `src/data/pests.ts` |
| General FAQ | `src/data/faq.ts` |
| Navigation labels, buttons, footer text | `src/i18n/index.ts` → `ui` |
| Page-specific copy (home, about, business, contact…) | the `const c = { en: {…}, ar: {…} }` block at the top of the file in `src/views/` |
| Privacy Policy / Terms | `src/views/Legal.astro` |
| Client logos strip (optional) | add files to `src/assets/clients/`, list them in `src/data/clients.ts`, set `FEATURES.showClientLogos = true` |

**Add a service:** append an object to `SERVICES` in `src/data/services.ts`. The service page, the
services index, the footer link, the contact-form option and the sitemap entry are all generated from it.
**Add a pest:** append to `PESTS` in `src/data/pests.ts` and choose a `specimen` illustration (see the
design system for drawing new ones).

**Writing conventions** (details in the design system): concise and professional; Western digits in both
languages; wrap phone numbers in `<bdi>` and use non-breaking spaces (`\u00a0`) so they never reverse or wrap
in Arabic text.

**No prices are published.** The site never shows rates or amounts — every call to action leads to a quote
request (form or WhatsApp). Keep it that way: do not add prices to pages, structured data or this repository.

**Warranties are mentioned for pre-construction termite treatment only.** Do not mention post-construction
warranty cover anywhere on the site.

---

## Credits and licences

- **Logo:** official Termitech master logo, used unmodified (resized by the build only). The favicon is a crop of the same artwork.
- **Illustrations, diagrams, icons and hero art:** drawn for this project; owned by Termitech.
- **Fonts:** IBM Plex Sans and IBM Plex Sans Arabic, SIL Open Font License 1.1 (`public/fonts/OFL-LICENSE.txt`).
- **WhatsApp glyph:** from Simple Icons (CC0); use follows WhatsApp brand guidelines for linking to a chat.
