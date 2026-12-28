/**
 * Contact form behaviour (progressive enhancement).
 * - Inline, bilingual validation messages
 * - "Send on WhatsApp": composes the enquiry and opens wa.me with the text prefilled
 * - "Send by email": POSTs to the form service and confirms inline;
 *   falls back to the visitor's email app if no access key is configured
 * - Spam protection: honeypot checkbox + minimum fill time
 * - Prefill from the URL: /contact/?service=termite-control
 */

type Msgs = { sending: string; sent: string; failed: string; wa: string; mail: string; again: string };
type Errs = { name: string; phone: string; email: string };

const MIN_FILL_MS = 2500;

export function initContactForms() {
  document.querySelectorAll<HTMLFormElement>('form[data-contact-form]').forEach((form) => {
    if (form.dataset.ready) return;
    form.dataset.ready = '1';
    setup(form);
  });
}

function setup(form: HTMLFormElement) {
  const lang = form.dataset.lang === 'ar' ? 'ar' : 'en';
  const msgs = JSON.parse(form.dataset.msgs ?? '{}') as Msgs;
  const errs = JSON.parse(form.dataset.errs ?? '{}') as Errs;
  const status = form.querySelector<HTMLElement>('[data-status]')!;
  const done = form.querySelector<HTMLElement>('[data-done]')!;
  const doneText = form.querySelector<HTMLElement>('[data-done-text]')!;
  const loadedAt = Date.now();

  form.noValidate = true;
  form.querySelector<HTMLButtonElement>('[data-wa-button]')?.removeAttribute('hidden');
  prefill(form);

  // Clear a field's error as soon as the visitor corrects it
  form.addEventListener('input', (e) => {
    const el = e.target as HTMLInputElement;
    if (el.getAttribute('aria-invalid') === 'true' && el.checkValidity()) setError(el, '');
  });

  form.querySelector('[data-again]')?.addEventListener('click', () => {
    form.removeAttribute('data-state');
    done.hidden = true;
    status.textContent = '';
    form.querySelector<HTMLInputElement>('input[name="name"]')?.focus();
  });

  const endpoint = form.dataset.endpoint;

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    // WebMCP: an AI agent filled the form as the tool `request_quote`. Send it by email, answer the agent.
    const agentEvent = event as SubmitEvent & { agentInvoked?: boolean; respondWith?: (result: Promise<string>) => void };
    if (agentEvent.agentInvoked && agentEvent.respondWith) {
      agentEvent.respondWith(forAgent());
      return;
    }
    const submitter = (event as SubmitEvent).submitter as HTMLButtonElement | null;
    const channel = submitter?.value === 'whatsapp' ? 'whatsapp' : 'email';
    say('');

    if (!validate(form, errs)) return;

    // Bots tick the hidden box or submit instantly: pretend success, send nothing.
    const trap = form.querySelector<HTMLInputElement>('input[name="botcheck"]');
    if (trap?.checked || Date.now() - loadedAt < MIN_FILL_MS) {
      finish(msgs.sent);
      return;
    }

    const data = new FormData(form);
    const text = compose(data, lang);

    if (channel === 'whatsapp') {
      const url = `https://wa.me/${form.dataset.wa}?text=${encodeURIComponent(text)}`;
      const win = window.open(url, '_blank', 'noopener');
      if (!win) window.location.href = url;
      say(msgs.wa);
      return;
    }

    if (!endpoint) {
      const subject = encodeURIComponent(form.dataset.subject ?? 'Website enquiry');
      window.location.href = `mailto:${form.dataset.mailto}?subject=${subject}&body=${encodeURIComponent(text)}`;
      say(msgs.mail);
      return;
    }

    await post(data);
  });

  /** Sends the request through the form service. True when it was accepted. */
  async function post(data: FormData): Promise<boolean> {
    data.delete('channel');
    data.delete('redirect');
    busy(true);
    say(msgs.sending);
    try {
      const res = await fetch(endpoint!, { method: 'POST', body: data, headers: { Accept: 'application/json' } });
      if (!res.ok) throw new Error(String(res.status));
      form.reset();
      finish(msgs.sent);
      return true;
    } catch {
      say(msgs.failed, 'error');
      return false;
    } finally {
      busy(false);
    }
  }

  /** The tool result returned to an AI agent, in plain English. */
  async function forAgent(): Promise<string> {
    const fallback = `Ask the person to message Termitech on WhatsApp (+${form.dataset.wa}) or email ${form.dataset.mailto}.`;
    if (!validate(form, errs)) {
      const bad = [...form.querySelectorAll<HTMLInputElement>('[aria-invalid="true"]')].map((el) => el.name);
      return `Not sent. Please correct these fields: ${bad.join(', ')}.`;
    }
    if (!endpoint) return `Not sent: online requests are not switched on yet. ${fallback}`;
    const data = new FormData(form);
    data.delete('botcheck');
    data.set('submitted_via', 'AI agent (WebMCP)');
    return (await post(data))
      ? 'Sent. Termitech will contact the person on the mobile number given, with a quote or to arrange an inspection.'
      : `Not sent: the request failed. ${fallback}`;
  }

  function say(message: string, tone: 'info' | 'error' = 'info') {
    status.textContent = message;
    status.dataset.tone = tone;
  }

  function finish(message: string) {
    say('');
    doneText.textContent = message;
    done.hidden = false;
    form.dataset.state = 'sent';
    done.setAttribute('tabindex', '-1');
    done.focus();
  }

  function busy(on: boolean) {
    form.querySelectorAll<HTMLButtonElement>('button[type="submit"]').forEach((b) => {
      b.disabled = on;
    });
    form.toggleAttribute('aria-busy', on);
  }
}

function validate(form: HTMLFormElement, errs: Errs): boolean {
  const checks: [string, keyof Errs][] = [
    ['name', 'name'],
    ['phone', 'phone'],
    ['email', 'email'],
  ];
  let first: HTMLInputElement | null = null;
  for (const [name, key] of checks) {
    const el = form.querySelector<HTMLInputElement>(`[name="${name}"]`);
    if (!el) continue;
    el.value = el.value.trim();
    const digits = el.value.replace(/\D/g, '').length;
    const phoneBad = name === 'phone' && el.value !== '' && (digits < 7 || digits > 15);
    if (!el.checkValidity() || phoneBad) {
      setError(el, errs[key]);
      first ??= el;
    } else {
      setError(el, '');
    }
  }
  first?.focus();
  return !first;
}

function setError(el: HTMLInputElement, message: string) {
  const box = document.getElementById(`${el.id}-err`);
  if (message) {
    el.setAttribute('aria-invalid', 'true');
  } else {
    el.removeAttribute('aria-invalid');
  }
  if (box) {
    box.textContent = message;
    box.hidden = !message;
  }
}

function compose(data: FormData, lang: 'en' | 'ar'): string {
  const v = (k: string) => String(data.get(k) ?? '').trim();
  const L =
    lang === 'ar'
      ? {
          hi: 'مرحباً تيرميتك، أود طلب عرض سعر.',
          name: 'الاسم',
          phone: 'الهاتف',
          email: 'البريد',
          emirate: 'الإمارة',
          for: 'بخصوص',
          company: 'الشركة',
          service: 'الخدمة',
          message: 'التفاصيل',
          from: 'أُرسلت من موقع termitech.ae',
        }
      : {
          hi: "Hello Termitech, I'd like to request a quote.",
          name: 'Name',
          phone: 'Phone',
          email: 'Email',
          emirate: 'Emirate',
          for: 'Enquiry for',
          company: 'Company',
          service: 'Service',
          message: 'Details',
          from: 'Sent from termitech.ae',
        };
  const lines = [L.hi, ''];
  const add = (label: string, value: string) => value && lines.push(`${label}: ${value}`);
  add(L.name, v('name'));
  add(L.phone, v('phone'));
  add(L.email, v('email'));
  add(L.emirate, v('emirate'));
  add(L.for, v('enquiry_for'));
  add(L.company, v('company'));
  add(L.service, v('service'));
  if (v('message')) lines.push('', `${L.message}:`, v('message'));
  lines.push('', L.from);
  return lines.join('\n');
}

function prefill(form: HTMLFormElement) {
  const params = new URLSearchParams(window.location.search);
  const slug = params.get('service');
  if (slug) {
    const select = form.querySelector<HTMLSelectElement>('select[name="service"]');
    const option = select?.querySelector<HTMLOptionElement>(`option[data-slug="${CSS.escape(slug)}"]`);
    if (select && option) select.value = option.value;
  }
  const kind = params.get('for');
  if (kind === 'business' || kind === 'construction') {
    const radios = form.querySelectorAll<HTMLInputElement>('input[name="enquiry_for"]');
    const target = kind === 'business' ? radios[1] : radios[2];
    if (target) target.checked = true;
  }
}
