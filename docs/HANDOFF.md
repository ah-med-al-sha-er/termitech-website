# Engineer handoff — Termitech website

Everything needed to take this repository live on GitHub Pages at **https://termitech.ae**, keep it
secure, and maintain it. The site is complete and production-ready: the work is configuration (GitHub,
DNS, form inbox) plus a short list of owner sign-offs.

**Estimated effort:** 1–2 hours of hands-on work, plus DNS propagation time.

---

## 0. What you are receiving

| Item | Detail |
|---|---|
| Framework | Astro 7 (static output). No server, database, CMS or framework runtime — nothing to patch at runtime. |
| Output | 63 static HTML pages, English (`/`) and Arabic (`/ar/`), plus sitemap, robots, manifest, security.txt |
| Client JavaScript | Three small vanilla TypeScript modules: `contact-form.ts`, `lens.ts` and `transitions.ts` (page-transition morphs) in `src/scripts/` |
| Styling | Plain modern CSS with design tokens (`src/styles/tokens.css`), logical properties for right-to-left, and a motion layer (`src/styles/motion.css`) |
| Fonts | Self-hosted IBM Plex Sans and Plex Sans Arabic. No Google Fonts or other third-party requests |
| Forms | WhatsApp (no backend) and email via Web3Forms (static-site form service) |
| Hosting | GitHub Pages, deployed by GitHub Actions (`.github/workflows/deploy.yml`) |
| Tested | Chrome/Playwright on 390 px and 1440 px, both languages: 0 console/CSP errors, 0 axe-core WCAG 2.2 AA violations, 0 html-validate errors, 0 broken links, Lighthouse 97–100 |

---

## 1. Owner sign-offs before launch

These are business decisions, not engineering tasks. Each is a one-line change once decided.
By the owner's instruction **no prices are published anywhere** (pages, structured data, source code): every
enquiry leads to a quote request.

| # | Item | Where | Current state |
|---|---|---|---|
| 1 | **Arabic trade name spelling.** The logo reads **تيرميتك**; the 2025 Arabic profile text uses **تيرميتيك**. The site follows the logo. Confirm against the trade licence. | `src/i18n/index.ts` (`brand`, `legalName`), `src/lib/schema.ts`, `src/views/Legal.astro` | تيرميتك |
| 2 | **Privacy policy and terms of use** are plain-language templates. Have legal counsel review them (UAE PDPL). | `src/views/Legal.astro` | Draft |
| 3 | **Tagline** "Serving your tomorrow." (from the 2025 company profile) appears in the footer. | `src/components/Footer.astro` | Shown |
| 4 | **Contact details:** office 04 229 4647, WhatsApp 050 888 1925, info@termitech.ae (also in security.txt). | `src/config/site.ts`, `public/.well-known/security.txt` | Confirmed by the owner |
| 5 | **Google Maps link** currently searches for "Termitech Pest Control Hor Al Anz East Dubai". Replace with the exact Google Business Profile URL if one exists. | `src/config/site.ts` → `CONTACT.mapsUrl` | Search link |
| 6 | **Client logos** (optional) — only with each client's written permission. | `src/data/clients.ts` | Off |
| 7 | **Warranty wording (decided).** Mention warranty certificates only for pre-construction termite treatment. Do not mention post-construction cover on the site. | `src/views/Home.astro`, `src/views/About.astro`, `src/data/faq.ts` | Done |

---

## 2. Launch, step by step

### Step 1 — Create the repository

1. Create (or use) a GitHub **organisation** for Termitech, e.g. `termitech`. An organisation keeps ownership
   with the company rather than an individual.
2. Create a repository, e.g. `termitech/website`.
   - GitHub Pages works from **public** repositories on GitHub Free. A **private** repository needs a paid
     plan (GitHub Team or above). The repository contains no secrets, so public is acceptable.
3. Turn on **two-factor authentication** for every member (Organisation → Settings → Authentication security).

### Step 2 — Push the code

```bash
cd termitech-website
git init
git add .
git commit -m "Termitech website v1"
git branch -M main
git remote add origin git@github.com:termitech/website.git
git push -u origin main
```

### Step 3 — Turn on GitHub Pages

Repository → **Settings → Pages → Build and deployment → Source: GitHub Actions**.

The push in Step 2 triggers **Deploy to GitHub Pages** (Actions tab). When it finishes, the site is live at
`https://ah-med-al-sha-er.github.io/termitech-website/`. Styles and links will look broken at that temporary address because
the site is built for the domain root — this is expected and resolves once the custom domain is set
(Step 5). Do **not** add a `base` path.

### Step 4 — The email form (Web3Forms): already connected

The access key for **info@termitech.ae** is in `src/config/site.ts` (`FORM.accessKey`). It is public by design
and is embedded in the page HTML. Free plan: 250 submissions per month. To change it, edit that line, or set a
repository variable named `WEB3FORMS_ACCESS_KEY`, which takes priority, and re-run the deploy workflow.

### Step 5 — Point the domain

> **Protect email first.** termitech.ae already receives email. Change **only** the `A`, `AAAA` and `www`
> records below. Do not touch `MX`, SPF/DKIM/DMARC `TXT` records or anything else.

**5a. Verify the domain for the organisation** (prevents domain takeover):
Organisation → **Settings → Pages → Add a domain** → `termitech.ae` → add the TXT record GitHub shows
(`_github-pages-challenge-termitech.termitech.ae`) at your DNS host → **Verify**. Keep that TXT record.

**5b. Set the custom domain:** Repository → **Settings → Pages → Custom domain** → `termitech.ae` → Save.
Every page then lives at `https://termitech.ae/<page>/`; the `www` address and the `github.io` address redirect there.
With Actions deployments this setting is what counts; the `public/CNAME` file is ignored by GitHub and
kept only to document the domain.

**5c. DNS records** at the registrar / DNS host for termitech.ae (remove old `@` and `www` web records first):

| Type | Host | Value |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| AAAA | `@` | `2606:50c0:8000::153` |
| AAAA | `@` | `2606:50c0:8001::153` |
| AAAA | `@` | `2606:50c0:8002::153` |
| AAAA | `@` | `2606:50c0:8003::153` |
| CNAME | `www` | `ah-med-al-sha-er.github.io` (the account name + `.github.io`, no repository name) |

With both the apex and `www` configured, GitHub redirects `www.termitech.ae` → `termitech.ae`.

Check propagation:

```bash
dig termitech.ae +noall +answer -t A
dig www.termitech.ae +noall +answer -t CNAME
```

**5d. HTTPS:** once the DNS check passes (minutes to a few hours), GitHub issues a certificate. Then tick
**Enforce HTTPS** in Settings → Pages. If the option stays greyed out for over 24 h, remove and re-add the
custom domain to re-trigger certificate issuance.

### Step 6 — Post-launch checks

- [ ] `https://termitech.ae/` and `https://termitech.ae/ar/` load over HTTPS; `http://` and `www.` redirect to them.
- [ ] Language switch keeps you on the equivalent page in both directions.
- [ ] Contact form → **Send by email** arrives at info@termitech.ae (check spam the first time).
- [ ] Contact form → **Send on WhatsApp** opens a chat with **+971 50 888 1925** and the message pre-filled (test on a phone).
- [ ] Mobile bottom bar: Call / WhatsApp / Get a quote work on iOS and Android.
- [ ] `https://termitech.ae/sitemap-index.xml`, `/robots.txt`, `/llms.txt`, `/.well-known/security.txt` and an unknown URL (bilingual 404) all respond.
- [ ] Share a page link in WhatsApp — the Termitech preview image appears.

### Step 7 — Search and listings

1. **Google Search Console:** add a *Domain* property for `termitech.ae` (DNS TXT verification), then submit
   `https://termitech.ae/sitemap-index.xml`. Repeat in **Bing Webmaster Tools**.
2. **Google Business Profile:** set the website to `https://termitech.ae/` (Arabic users can be linked to `/ar/`).
3. Each page already ships titles, descriptions, canonical URLs, `hreflang` (en/ar), Open Graph tags and
   schema.org data (LocalBusiness with its service catalogue, Service, FAQPage, BreadcrumbList).
   `robots.txt` welcomes search and AI crawlers by name, and `llms.txt` gives AI assistants a plain summary;
   both are generated from the site's data at build time.
4. After each deployment the workflow sends the sitemap's pages to **IndexNow**, so Bing and the engines that share
   it re-read them quickly. The key is the `.txt` file in `public/`; the same value is in `deploy.yml`.

### Step 8 — Quote requests from AI agents (optional)

The quote form already works for AI agents that use the page like a person. Two optional additions make it
a proper tool for them (a WebMCP origin-trial token, and a small agent endpoint on Cloudflare): see
[`AGENTS.md`](AGENTS.md).

---

## 3. How the contact form works

`src/components/ContactForm.astro` + `src/scripts/contact-form.ts` — one form, two delivery channels.

| Button | What happens | Backend |
|---|---|---|
| **Send on WhatsApp** | Validates, composes a readable message (name, phone, emirate, enquiry type, service, details) in the page language, opens `wa.me/971502448934?text=…` | None |
| **Send by email** | Validates, `POST`s the form to Web3Forms with `Accept: application/json`, shows an inline confirmation | Web3Forms |
| **No JavaScript** | The form posts by email and Web3Forms redirects to `/contact/thanks/`; a plain WhatsApp link is shown | Web3Forms |
| **No access key set** | "Send by email" opens the visitor's email app, pre-written | None |

- **Spam protection:** hidden honeypot checkbox (`botcheck`) and a minimum fill time of 2.5 s — bots get a
  fake success and nothing is sent — plus Web3Forms' own server-side filtering. No CAPTCHA, no third-party script.
- **Prefill:** `/contact/?service=termite-control#request` pre-selects the service; `?for=business` pre-selects the enquiry type.
  Service pages link this way automatically.
- **Validation messages** are bilingual and announced to screen readers (`aria-invalid`, `aria-describedby`, `role="status"`).
- **Switching provider** (e.g. Formspree): change `FORM.endpoint` and `FORM.origin` in `src/config/site.ts`
  (the CSP updates itself from these values), and adjust the hidden fields at the top of the form
  (`access_key` / `botcheck` are Web3Forms names; Formspree uses the endpoint URL and `_gotcha`).

---

## 4. Security

**In place**

- **Static only.** No server, database, admin panel or plugins to attack.
- **Content-Security-Policy on every page** (Astro `security.csp`, set in `astro.config.ts`): scripts and styles are
  allowed by SHA-256 hash only; `default-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `frame-src 'none'`,
  `form-action` limited to the site, Web3Forms and WhatsApp, `connect-src` limited to the site and Web3Forms,
  `upgrade-insecure-requests`. Verified in Chrome: zero violations across all 63 pages.
- **No third-party code or tracking:** fonts, icons and illustrations are self-hosted; no analytics, cookies or embeds.
  No cookie banner is needed.
- **Referrer policy** `strict-origin-when-cross-origin`; every external link uses `rel="noopener noreferrer"`.
- **Supply chain:** `package-lock.json` committed and installed with `npm ci`; GitHub Actions pinned to full
  commit SHAs; workflows run with least-privilege `permissions`; `persist-credentials: false` on checkout;
  pull requests run `npm audit --audit-level=critical`; **Dependabot** opens weekly npm and monthly Actions updates.
- **security.txt** (RFC 9116) at `/.well-known/security.txt`. Renew its `Expires` date every year.
- **Domain takeover protection** via GitHub domain verification (Step 5a).

**Limits of GitHub Pages, and the optional fix**

GitHub Pages cannot send custom HTTP response headers. A `<meta>` CSP cannot express `frame-ancestors`, so
clickjacking protection (`frame-ancestors 'none'` / `X-Frame-Options`), `Permissions-Policy` and a custom
`Strict-Transport-Security` header are not possible on Pages alone. The site has no logged-in actions, so the
practical risk is low. If you want those headers, put **Cloudflare** (free plan) in front:

1. Complete Steps 5–5d first so GitHub issues its certificate, then move DNS to Cloudflare with the web records proxied.
2. SSL/TLS mode: **Full (strict)**. If GitHub's certificate later fails to renew while proxied, switch the
   `@`/`www` records to *DNS only* until it renews, then proxy them again.
3. Rules → Transform Rules → *Modify response header*: add
   `Content-Security-Policy: frame-ancestors 'none'` (header policies combine with the page's meta policy),
   `X-Frame-Options: DENY`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`,
   `Strict-Transport-Security: max-age=31536000; includeSubDomains`.
   Only add `includeSubDomains` once every subdomain (including mail-related ones) serves HTTPS.

**Repository hygiene**

- Branch protection on `main`: require pull requests and the **Check pull request** workflow to pass.
- Keep **Settings → Actions → General → Workflow permissions** at *Read repository contents*.
- Enable **Dependabot security updates** and **secret scanning** (Settings → Code security).

**If you add something third-party later** (analytics, a map embed, a chat widget), its domains must be added to
`security.csp.directives` in `astro.config.ts`, and the Privacy Policy must be updated. Prefer cookieless,
privacy-friendly analytics (e.g. Cloudflare Web Analytics or Plausible).

---

## 5. Performance and accessibility

- Lighthouse (mobile profile, local): Performance 97–100, Accessibility 100, Best Practices 100, SEO 100.
- Home page: ~65 KB of compressed HTML including the inline hero and specimen drawings; fonts are subset by script
  (`unicode-range`), so English pages never download the Arabic font and vice versa (except the one header word).
- Metric-matched fallback font prevents layout shift while Plex loads.
- WCAG 2.2 AA: semantic landmarks, skip link, visible focus, 44 px touch targets, labelled form fields with
  inline errors, `prefers-reduced-motion` respected (hero lens stops drifting; view transitions off).
- Keep it that way: add images through `astro:assets` (`<Image>` / `<Picture>`) so they are resized and converted
  to AVIF/WebP automatically, and keep new interface text in both languages.

---

## 6. Maintenance

| Task | How |
|---|---|
| Edit content | See *Editing content* in the README. Commit to a branch, open a PR, merge — it deploys automatically. |
| Preview a change locally | `npm run build && npm run preview` (the CSP is only active in build/preview, not `npm run dev`). |
| Dependency updates | Review and merge Dependabot PRs; the PR check builds the site first. For Astro major versions run `npx @astrojs/upgrade` and read the upgrade guide. |
| Yearly | Renew `Expires` in `public/.well-known/security.txt`; confirm the Web3Forms key still works; re-check the privacy policy date. |
| "Years of experience" | Calculated at build time from 1996 — it updates on the next deploy after New Year. |

---

## 7. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| GitHub shows a 404 for the whole site | Settings → Pages → Source must be **GitHub Actions**; check the latest workflow run succeeded. |
| Site loads without styles at `github.io/website/` | Expected before the custom domain is set — the site is built for the domain root. |
| Custom domain keeps "resetting" | Set it in Settings → Pages (Actions deployments ignore `CNAME`). Make sure the `www` CNAME points to `<org>.github.io`. |
| "Enforce HTTPS" unavailable | DNS not yet correct or certificate pending. Wait, then remove/re-add the custom domain. |
| Email form shows an error | The Web3Forms key in `src/config/site.ts` is wrong or its monthly limit is used up. Check the browser console for a CSP `connect-src` message if the provider was changed. |
| A new script or style is blocked | Inline `style=""` attributes and unbundled scripts are blocked by design. Put styles in a component `<style>` block and scripts in `src/scripts/`. |
| Arabic phone numbers appear reversed | Wrap them in `<bdi>` and use non-breaking spaces (see `CONTACT` in `src/config/site.ts`). |
