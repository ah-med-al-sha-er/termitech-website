/**
 * ─────────────────────────────────────────────────────────────────────────────
 *  SITE CONFIGURATION — the single source of truth for business details.
 *  Change contact numbers, emails, feature flags and the form provider here.
 * ─────────────────────────────────────────────────────────────────────────────
 */

export const SITE_URL = 'https://termitech.ae';

/** Email form delivery. Web3Forms is the default (free tier: 250 submissions / month).
 *  The access key is public by design: it is visible in the page source and only lets
 *  messages be sent to info@termitech.ae. A repository variable named WEB3FORMS_ACCESS_KEY
 *  overrides it. Without a key, the form opens the visitor's email app instead. */
export const FORM = {
  endpoint: 'https://api.web3forms.com/submit',
  origin: 'https://api.web3forms.com',
  accessKey: (import.meta.env.PUBLIC_WEB3FORMS_ACCESS_KEY || '8f12d502-44d4-443e-ac8a-a5af640c643b').trim(),
} as const;

export const COMPANY = {
  founded: 1996,
  /** Calculated at build time, so the site never shows an outdated figure. */
  yearsInService: new Date().getFullYear() - 1996,
  regularContractClients: '20+',
  licensedEmirates: ['dubai', 'abuDhabi', 'sharjah'] as const,
} as const;

/** Phone numbers use non-breaking spaces (\u00a0) so they never wrap across lines. */
export const CONTACT = {
  /** Office landline (from the 2025 company profile). */
  office: { display: '04\u00a0229\u00a04647', intl: '+971\u00a04\u00a0229\u00a04647', href: 'tel:+97142294647' },
  /** WhatsApp line for enquiries and quotes. */
  whatsappLine: { display: '050\u00a0888\u00a01925', intl: '+971\u00a050\u00a0888\u00a01925' },
  fax: { display: '04\u00a0238\u00a08901', intl: '+971\u00a04\u00a0238\u00a08901' },
  /** Digits only, international format, no "+" — required by wa.me links. */
  whatsapp: '971508881925',
  email: 'info@termitech.ae',
  poBox: '92966',
  /** Address, position and hours match the company's Google Business Profile. Keep them identical. */
  geo: { lat: 25.2812673, lng: 55.3542514 },
  hours: { days: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'], opens: '08:00', closes: '17:30' },
  /** The Google Business Profile (map, directions and reviews). */
  mapsUrl: 'https://www.google.com/maps?cid=5646800102133743773',
} as const;

/** Optional agent features, set as repository variables at build time (docs/AGENTS.md). */
export const AGENTS = {
  /** Base URL of the agent endpoint in agents/ (for example https://agents.termitech.ae). Empty: not deployed. */
  apiUrl: (import.meta.env.PUBLIC_AGENT_API_URL ?? '').trim().replace(/\/+$/, ''),
  /** Chrome origin-trial token that switches WebMCP on for visitors to termitech.ae. */
  webmcpToken: (import.meta.env.PUBLIC_WEBMCP_TOKEN ?? '').trim(),
} as const;

export const FEATURES = {
  /** Client logo strip on the home page. Add approved logos to src/data/clients.ts first. */
  showClientLogos: false,
} as const;
