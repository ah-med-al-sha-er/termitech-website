import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { SITE_URL, FORM } from './src/config/site';

// https://docs.astro.build/en/reference/configuration-reference/
export default defineConfig({
  site: SITE_URL,
  trailingSlash: 'always',
  // Keep HTML-aware whitespace handling (Astro 7 defaults to JSX rules, which can
  // join words that sit on separate lines around inline elements).
  compressHTML: true,

  i18n: {
    locales: ['en', 'ar'],
    defaultLocale: 'en',
    routing: { prefixDefaultLocale: false },
  },

  integrations: [
    sitemap({
      i18n: { defaultLocale: 'en', locales: { en: 'en-AE', ar: 'ar-AE' } },
      filter: (page) => !page.includes('/thanks/'),
    }),
  ],

  security: {
    // Astro writes a <meta http-equiv="content-security-policy"> tag into every page and
    // adds hashes for its own scripts and styles. GitHub Pages cannot send custom HTTP
    // headers, so this is the strongest policy available on that host.
    csp: {
      algorithm: 'SHA-256',
      directives: [
        "default-src 'self'",
        "img-src 'self' data:",
        "font-src 'self'",
        `connect-src 'self' ${FORM.origin}`,
        `form-action 'self' ${FORM.origin} https://wa.me https://api.whatsapp.com`,
        "frame-src 'none'",
        "object-src 'none'",
        "base-uri 'self'",
        "manifest-src 'self'",
        "worker-src 'none'",
        'upgrade-insecure-requests',
      ],
    },
  },

  build: {
    // Small stylesheets are inlined (and hashed by the CSP above); larger ones are cached files.
    inlineStylesheets: 'auto',
  },
});
