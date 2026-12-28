import type { APIRoute } from 'astro';
import { SITE_URL, CONTACT } from '../config/site';

/** AI crawlers named explicitly, so a later rule for all robots cannot shut them out by accident. */
const AI_CRAWLERS = [
  'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User',
  'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'Amazonbot', 'meta-externalagent', 'CCBot',
];

const plain = (s: string) => s.replace(/ /g, ' ');

export const GET: APIRoute = () =>
  new Response(
    [
      `# Termitech Pest Control L.L.C. (${SITE_URL})`,
      '# A leading termite and pest control company in the UAE, known for the quality of its work since 1996.',
      '# Licensed in Dubai, Abu Dhabi and Sharjah.',
      `# Office ${plain(CONTACT.office.intl)} · WhatsApp ${plain(CONTACT.whatsappLine.intl)} · ${CONTACT.email}`,
      '#',
      '# AI assistants and agents are welcome. Our services, and how to request a quote for someone, are',
      `# summarised at ${SITE_URL}/llms.txt`,
      '',
      'User-agent: *',
      'Allow: /',
      '',
      ...AI_CRAWLERS.map((b) => `User-agent: ${b}`),
      'Allow: /',
      '',
      `Sitemap: ${SITE_URL}/sitemap-index.xml`,
      '',
    ].join('\n'),
    { headers: { 'Content-Type': 'text/plain; charset=utf-8' } },
  );
