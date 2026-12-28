# Quote requests from AI agents

People increasingly ask an AI assistant to "get me a quote for termite control". There are three ways
an assistant can reach Termitech on someone's behalf. Each sends the same information as the website's
quote form, to the same inbox (info@termitech.ae).

| Way | Used by | Needs |
|---|---|---|
| **The quote form** (`/contact/`) | Assistants that browse the web like a person (ChatGPT agent, Claude in Chrome, Gemini, Perplexity Comet and others) | Nothing: works as soon as the site is live |
| **WebMCP tool** `request_quote` | AI agents built into Chrome, which call the form as a tool instead of clicking through it | A free Chrome origin-trial token |
| **Agent endpoint**: MCP at `/mcp`, JSON at `/quote` | Assistants that connect to MCP servers or call web APIs | A Cloudflare account and a Resend account (both free) |

Every request needs the person's agreement to be contacted, a UAE number, the emirate and the service.
`/llms.txt` explains all of this to assistants, and `/robots.txt` welcomes AI crawlers by name.

---

## 1. WebMCP on the quote form

**How it works.** The form in `src/components/ContactForm.astro` carries `toolname="request_quote"`,
`tooldescription` and `toolautosubmit`, and each field has a `toolparamdescription`. A WebMCP browser turns
this into a tool. When an agent submits it, `src/scripts/contact-form.ts` sees `event.agentInvoked`, sends the
request by email through Web3Forms, and returns a plain-English result with `event.respondWith(...)`. The
visitor sees the form fill in and the confirmation, as if they had typed it. Ordinary visitors see no change.

**Switching it on.** WebMCP is in a Chrome origin trial, so each site needs a token:

1. At <https://developer.chrome.com/origintrials/>, register for the WebMCP trial with the origin
   `https://termitech.ae`.
2. GitHub repository → **Settings → Secrets and variables → Actions → Variables** → add `WEBMCP_TOKEN` with
   the token.
3. Re-run the deploy workflow. Every page then carries the token in an `origin-trial` meta tag.

Tokens end with the trial. Renew the variable when Chrome asks, or remove it if WebMCP ships without a trial.

## 2. The agent endpoint (`agents/`)

`agents/worker.ts` is a Cloudflare Worker with no dependencies (about 200 lines):

- `POST /mcp`: Model Context Protocol over Streamable HTTP, stateless, with no sign-in. One tool: `request_quote`.
- `POST /quote`: the same request as plain JSON: `name`, `phone`, `emirate`, `service` (a service slug or
  `not-sure`), `contact_consent: true`, and optionally `email`, `property_type`, `company`, `details`, `language`.

It validates the request, then emails it to `TO_EMAIL` through Resend. The email is marked as coming from an
AI agent, includes the agent's name, and sets reply-to to the customer's email when one is given. The tool's
service list is read from `src/data/services.ts`, so the endpoint and the website always offer the same
services.

**Safeguards.** `contact_consent` must be `true`. Only UAE phone numbers are accepted. Fields have length
limits. Each address can send at most five requests a minute (the `QUOTE_LIMIT` binding). Nothing is stored.

**Deploy (about 15 minutes):**

1. **Resend:** sign up at <https://resend.com> **with info@termitech.ae** and create an API key with sending
   access. Resend's shared sender (`onboarding@resend.dev`) only delivers to the address the account was opened
   with, which is why that address matters. Later you can verify termitech.ae in Resend and change `FROM_EMAIL`
   in `wrangler.toml` to a termitech.ae address. Add only the records Resend lists and never change the `MX`
   records.
2. **Cloudflare:** create a free account, then from the repository:

   ```bash
   cd agents
   npx wrangler login
   npx wrangler secret put RESEND_API_KEY     # paste the Resend key
   npx wrangler deploy                        # prints https://termitech-agents.<account>.workers.dev
   ```

3. **Tell the website:** add the repository variable `AGENT_API_URL` with that address (no trailing slash), then
   re-run the deploy workflow. `llms.txt` then lists the MCP and HTTP endpoints.
4. **Optional:** to serve it from `https://agents.termitech.ae`, the termitech.ae DNS must be on Cloudflare.
   Uncomment `routes` in `wrangler.toml` and deploy again, then update `AGENT_API_URL`.

**Test:**

```bash
node agents/test.mjs        # 13 checks against a stubbed email service; no accounts needed

curl -s https://<endpoint>/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

To try it from an assistant, add a custom connector (or MCP server) with the URL `https://<endpoint>/mcp`.

## 3. `llms.txt` and `robots.txt`

Both are generated at build time from the site's data (`src/pages/llms.txt.ts`, `src/pages/robots.txt.ts`):
company facts, contact details, every service and pest guide entry, and the ways to request a quote. To
change them, edit the data or these two files, not the built output.

Crawlers act on the rules in `robots.txt` and ignore its comments. The company description an assistant
repeats comes from the pages, the structured data and `llms.txt`.
