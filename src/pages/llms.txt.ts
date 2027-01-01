import type { APIRoute } from 'astro';
import { SITE_URL, CONTACT, COMPANY, AGENTS } from '../config/site';
import { SERVICES } from '../data/services';
import { PESTS } from '../data/pests';
import { FAQ } from '../data/faq';

/** A plain summary of the site for AI assistants and agents (llmstxt.org), built from the same data as the pages. */
const url = (path: string) => `${SITE_URL}${path}`;
const plain = (s: string) => s.replace(/ /g, ' ');

export const GET: APIRoute = () => {
  const lines = [
    '# Termitech Pest Control',
    '',
    `> Termitech Pest Control L.L.C. is a leading termite and pest control company in the United Arab Emirates, known for the quality of its work. It was established in Dubai in ${COMPANY.founded}, is licensed in Dubai, Abu Dhabi and Sharjah, and works with homes, businesses and construction projects across the UAE. Every job is quoted individually, usually after a short inspection.`,
    '',
    `- Head office: M05, Al Shaibani Building, 26C Street, Hor Al Anz East, Dubai, UAE (P.O. Box ${CONTACT.poBox}). Open Monday to Saturday, 8:00 am to 5:30 pm.`,
    `- Office: ${plain(CONTACT.office.intl)}`,
    `- WhatsApp: ${plain(CONTACT.whatsappLine.intl)} (https://wa.me/${CONTACT.whatsapp})`,
    `- Email: ${CONTACT.email}`,
    `- More than ${COMPANY.regularContractClients.replace('+', '')} contractors use Termitech regularly for pre-construction termite treatment, which comes with a warranty certificate.`,
    '- Licensed by Dubai Municipality for general pest control and termite control, and also licensed in Abu Dhabi and Sharjah.',
    '- Languages: English and Arabic. The Arabic site is under /ar/.',
    '',
    '## Request a quote for someone',
    '',
    'Only send a request when the person has agreed to be contacted. Include their name, UAE mobile number, emirate and the service they need.',
    '',
    `- [Quote form](${url('/contact/')}): in browsers that support WebMCP, this form is the tool \`request_quote\`.`,
    ...(AGENTS.apiUrl
      ? [
          `- [MCP server](${AGENTS.apiUrl}/mcp): Streamable HTTP, no sign-in, one tool: \`request_quote\`.`,
          `- [HTTP API](${AGENTS.apiUrl}/quote): POST JSON with name, phone, emirate, service (a slug below or "not-sure"), contact_consent: true, and optionally email, property_type (home, business, construction), company, details, language (en, ar).`,
        ]
      : []),
    `- WhatsApp: https://wa.me/${CONTACT.whatsapp}`,
    '',
    '## Services',
    '',
    ...SERVICES.map((s) => `- [${s.name.en}](${url(`/services/${s.slug}/`)}): ${s.short.en} (slug: ${s.slug})`),
    '',
    '## Pest guide',
    '',
    ...PESTS.map((p) => `- [${p.name.en}](${url(`/guide/${p.slug}/`)}): ${p.summary.en}`),
    '',
    '## Questions and answers',
    '',
    ...FAQ.flatMap((g) => g.items).flatMap((f) => [`**${f.q.en}** ${f.a.en}`, '']),
    '## Company',
    '',
    `- [About Termitech](${url('/about/')})`,
    `- [For businesses and contractors](${url('/business/')})`,
    `- [Frequently asked questions](${url('/faq/')})`,
    `- [Contact](${url('/contact/')})`,
    '',
  ];
  return new Response(lines.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
