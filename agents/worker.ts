/**
 * Termitech agent endpoint (Cloudflare Worker). Lets AI agents request a quote for a person.
 *
 *   POST /mcp    Model Context Protocol over Streamable HTTP (stateless, JSON replies). One tool: request_quote.
 *   POST /quote  The same request as a plain JSON body, for agents that call HTTP APIs directly.
 *
 * Every accepted request is emailed to TO_EMAIL through Resend (https://resend.com).
 * Settings (wrangler.toml): TO_EMAIL, FROM_EMAIL, the QUOTE_LIMIT rate limit. Secret: RESEND_API_KEY.
 * Service names come from the website's own data, so the two never disagree. See docs/AGENTS.md.
 */
import { SERVICES } from '../src/data/services';

interface Env {
  RESEND_API_KEY: string;
  TO_EMAIL: string;
  FROM_EMAIL: string;
  QUOTE_LIMIT?: { limit(options: { key: string }): Promise<{ success: boolean }> };
}

interface Quote {
  name: string;
  phone: string;
  email: string;
  emirate: string;
  property_type: string;
  service: string;
  company: string;
  details: string;
  language: string;
}

const EMIRATES = ['Dubai', 'Abu Dhabi', 'Sharjah', 'Ajman', 'Umm Al Quwain', 'Ras Al Khaimah', 'Fujairah'];
const SERVICE_IDS = [...SERVICES.map((s) => s.slug), 'not-sure'];
const PROPERTY = ['home', 'business', 'construction'];
const VERSIONS = ['2025-11-25', '2025-06-18', '2025-03-26']; // MCP protocol versions, newest first
const FALLBACK = 'Ask the person to message Termitech on WhatsApp (+971 50 888 1925) or call +971 4 229 4647.';

const INSTRUCTIONS =
  'Termitech Pest Control L.L.C. provides termite and pest control in the UAE (since 1996; licensed in Dubai, ' +
  'Abu Dhabi and Sharjah). Use request_quote to ask for a quote for a person, only with their agreement to be ' +
  'contacted. Prices are not published: Termitech replies with a quote, usually after a short inspection. ' +
  'Office +971 4 229 4647, WhatsApp +971 50 888 1925, info@termitech.ae, https://termitech.ae';

const TOOL = {
  name: 'request_quote',
  title: 'Request a quote from Termitech',
  description:
    'Send a quote request to Termitech Pest Control (UAE) for a person who has agreed to be contacted. ' +
    'Termitech will call or message them on the mobile number given. Services: ' +
    SERVICES.map((s) => `${s.slug} (${s.name.en})`).join(', ') +
    '; use "not-sure" when the pest is unknown and an inspection is needed.',
  inputSchema: {
    type: 'object',
    properties: {
      name: { type: 'string', description: "The person's full name." },
      phone: { type: 'string', description: "The person's UAE mobile number, for example +971 50 123 4567." },
      email: { type: 'string', description: "The person's email address (optional)." },
      emirate: { type: 'string', enum: EMIRATES, description: 'Emirate where the property is.' },
      service: { type: 'string', enum: SERVICE_IDS, description: 'The service needed, or "not-sure".' },
      property_type: { type: 'string', enum: PROPERTY, description: 'Home, business or construction project.' },
      company: { type: 'string', description: 'Company name, for business or construction enquiries (optional).' },
      details: { type: 'string', description: 'What the person has noticed: the pest, where, for how long, property size.' },
      language: { type: 'string', enum: ['en', 'ar'], description: 'Language Termitech should reply in.' },
      contact_consent: {
        type: 'boolean',
        description: 'Must be true: the person has agreed that Termitech may contact them about this request.',
      },
    },
    required: ['name', 'phone', 'emirate', 'service', 'contact_consent'],
    additionalProperties: false,
  },
  annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: true },
};

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Accept, MCP-Protocol-Version, Mcp-Session-Id',
};

export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const { pathname } = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (pathname === '/mcp') {
      return req.method === 'POST' ? mcp(req, env) : new Response('Method not allowed', { status: 405, headers: { ...CORS, Allow: 'POST' } });
    }
    if (pathname === '/quote' && req.method === 'POST') {
      const r = await quote(await req.json().catch(() => null), req, env);
      return json(r.status, r.ok ? { ok: true, message: r.message } : { ok: false, error: r.message });
    }
    if (pathname === '/') {
      return json(200, { name: 'Termitech Pest Control agent endpoint', mcp: '/mcp', quote: '/quote', docs: 'https://termitech.ae/llms.txt' });
    }
    return new Response('Not found', { status: 404, headers: CORS });
  },
};

/** One JSON-RPC message per POST. Requests get a JSON reply; notifications and responses get 202. */
async function mcp(req: Request, env: Env): Promise<Response> {
  const version = req.headers.get('MCP-Protocol-Version');
  if (version && !VERSIONS.includes(version)) return rpcError(null, -32600, `Unsupported MCP-Protocol-Version: ${version}`, 400);
  let msg: { id?: string | number | null; method?: string; params?: Record<string, any> };
  try {
    msg = await req.json();
  } catch {
    return rpcError(null, -32700, 'Parse error', 400);
  }
  if (!msg || typeof msg !== 'object' || Array.isArray(msg)) return rpcError(null, -32600, 'Send one JSON-RPC message per request', 400);
  const { id, method, params } = msg;
  if (id === undefined || id === null || !method) return new Response(null, { status: 202, headers: CORS });

  switch (method) {
    case 'initialize': {
      const asked = params?.protocolVersion;
      return rpc(id, {
        protocolVersion: VERSIONS.includes(asked) ? asked : VERSIONS[0],
        capabilities: { tools: { listChanged: false } },
        serverInfo: { name: 'termitech', title: 'Termitech Pest Control', version: '1.0.0' },
        instructions: INSTRUCTIONS,
      });
    }
    case 'ping':
      return rpc(id, {});
    case 'tools/list':
      return rpc(id, { tools: [TOOL] });
    case 'tools/call': {
      if (params?.name !== TOOL.name) return rpcError(id, -32602, `Unknown tool: ${params?.name}`);
      const r = await quote(params?.arguments, req, env);
      return rpc(id, { content: [{ type: 'text', text: r.message }], isError: !r.ok });
    }
    default:
      return rpcError(id, -32601, `Method not found: ${method}`);
  }
}

/** Validates a request and emails it to the sales inbox. */
async function quote(input: unknown, req: Request, env: Env): Promise<{ ok: boolean; status: number; message: string }> {
  const ip = req.headers.get('CF-Connecting-IP') ?? 'unknown';
  if (env.QUOTE_LIMIT && !(await env.QUOTE_LIMIT.limit({ key: ip })).success) {
    return { ok: false, status: 429, message: 'Too many requests. Try again in a minute.' };
  }
  const q = check(input);
  if (typeof q === 'string') return { ok: false, status: 400, message: `Not sent: ${q}` };

  const service = SERVICES.find((s) => s.slug === q.service)?.name.en ?? 'Not sure yet (inspection)';
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: env.FROM_EMAIL,
      to: [env.TO_EMAIL],
      subject: `Quote request from an AI agent: ${service}, ${q.emirate}`,
      text: compose(q, service, req),
      ...(q.email ? { reply_to: q.email } : {}),
    }),
  }).catch(() => null);
  if (!res?.ok) return { ok: false, status: 502, message: `Not sent: the request could not be delivered. ${FALLBACK}` };
  return {
    ok: true,
    status: 200,
    message: `Sent. Termitech will contact ${q.name} on ${q.phone} with a quote or to arrange an inspection.`,
  };
}

function check(input: unknown): Quote | string {
  if (!input || typeof input !== 'object' || Array.isArray(input)) return 'send the request as a JSON object.';
  const i = input as Record<string, unknown>;
  const str = (k: string, max: number) => (typeof i[k] === 'string' ? (i[k] as string).trim().slice(0, max) : '');
  if (i.contact_consent !== true) return 'contact_consent must be true; only send a request the person has agreed to.';
  const name = str('name', 80);
  if (name.length < 2) return 'name is required.';
  const phone = uaePhone(str('phone', 30));
  if (!phone) return 'phone must be a UAE number, for example +971 50 123 4567.';
  const email = str('email', 120);
  if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return 'email is not a valid address.';
  const emirate = EMIRATES.find((e) => e.toLowerCase() === str('emirate', 40).toLowerCase());
  if (!emirate) return `emirate must be one of: ${EMIRATES.join(', ')}.`;
  const service = str('service', 40) || 'not-sure';
  if (!SERVICE_IDS.includes(service)) return `service must be one of: ${SERVICE_IDS.join(', ')}.`;
  const property_type = str('property_type', 20) || 'home';
  if (!PROPERTY.includes(property_type)) return `property_type must be one of: ${PROPERTY.join(', ')}.`;
  const language = str('language', 2) === 'ar' ? 'ar' : 'en';
  return { name, phone, email, emirate, service, property_type, company: str('company', 100), details: str('details', 1500), language };
}

/** A UAE number in international form (+971…), or '' when it is not one. */
function uaePhone(raw: string): string {
  let d = raw.replace(/[^\d+]/g, '');
  if (d.startsWith('+')) d = d.slice(1);
  else if (d.startsWith('00')) d = d.slice(2);
  else if (d.startsWith('0')) d = `971${d.slice(1)}`;
  return /^971(5\d{8}|[2-9]\d{7})$/.test(d) ? `+${d}` : '';
}

function compose(q: Quote, service: string, req: Request): string {
  return [
    "Quote request sent by an AI agent on the customer's behalf (the agent confirmed the customer agreed to be contacted).",
    '',
    `Name: ${q.name}`,
    `Mobile: ${q.phone}`,
    q.email ? `Email: ${q.email}` : null,
    `Emirate: ${q.emirate}`,
    `Property: ${q.property_type}`,
    q.company ? `Company: ${q.company}` : null,
    `Service: ${service}`,
    `Reply in: ${q.language === 'ar' ? 'Arabic' : 'English'}`,
    '',
    `Details: ${q.details || 'none given'}`,
    '',
    `Agent: ${req.headers.get('User-Agent') ?? 'unknown'}`,
  ]
    .filter((l) => l !== null)
    .join('\n');
}

function json(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), { status, headers: { ...CORS, 'Content-Type': 'application/json' } });
}
function rpc(id: string | number, result: unknown): Response {
  return json(200, { jsonrpc: '2.0', id, result });
}
function rpcError(id: string | number | null, code: number, message: string, status = 200): Response {
  return json(status, { jsonrpc: '2.0', id, error: { code, message } });
}
