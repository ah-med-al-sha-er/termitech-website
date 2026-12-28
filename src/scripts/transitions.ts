/**
 * Shared-element page transitions (progressive enhancement).
 *
 * When a visitor follows a card from a list (pest guide, services, home page) to its
 * detail page, the card's plate and title morph into the page's plate and heading.
 * Going back up reverses it. Only the link that was followed is named, so each page
 * carries at most one element per name.
 *
 * Markup contract
 *   list page:   <a data-vt-link href="/guide/termites/"> … <x data-vt="vt-plate"> … <y data-vt="vt-title">
 *   detail page: <x data-vt-hero="vt-plate"> … <h1 data-vt-hero="vt-title">
 *
 * Browsers without cross-document View Transitions (or the Navigation API) simply load
 * the page; browsers with View Transitions but without these events get the cross-fade.
 */

type VT = { ready: Promise<void>; finished: Promise<void> };

/** Pathname without a trailing index.html, so /guide/ and /guide/index.html compare equal. */
const path = (url: string) => new URL(url, location.href).pathname.replace(/index\.html$/, '');
/** "/guide/" is a parent of "/guide/termites/"; the home page is a parent of everything in its language. */
const isParent = (parent: string, child: string) => parent !== child && child.startsWith(parent);

function assign(els: Iterable<HTMLElement>, attr: 'vt' | 'vtHero', vt: VT, clearOn: 'ready' | 'finished') {
  const named: HTMLElement[] = [];
  for (const el of els) {
    const n = el.dataset[attr];
    if (!n) continue;
    el.style.setProperty('view-transition-name', n);
    named.push(el);
  }
  vt[clearOn].finally(() => named.forEach((el) => el.style.removeProperty('view-transition-name')));
}

function cardFor(target: string) {
  return [...document.querySelectorAll<HTMLAnchorElement>('a[data-vt-link]')].find((a) => path(a.href) === target);
}

// Outgoing page.
addEventListener('pageswap', (e: Event) => {
  const ev = e as Event & { viewTransition?: VT; activation?: { entry?: { url?: string } } };
  const to = ev.activation?.entry?.url;
  if (!ev.viewTransition || !to) return;
  const target = path(to);
  const here = path(location.href);

  const card = cardFor(target);
  if (card) {
    assign(card.querySelectorAll<HTMLElement>('[data-vt]'), 'vt', ev.viewTransition, 'finished');
  } else if (isParent(target, here)) {
    assign(document.querySelectorAll<HTMLElement>('[data-vt-hero]'), 'vtHero', ev.viewTransition, 'finished');
  }
});

// Incoming page.
addEventListener('pagereveal', (e: Event) => {
  const ev = e as Event & { viewTransition?: VT };
  const nav = (globalThis as { navigation?: { activation?: { from?: { url?: string } } } }).navigation;
  const from = nav?.activation?.from?.url;
  if (!ev.viewTransition || !from) return;
  const source = path(from);
  const here = path(location.href);

  if (isParent(here, source)) {
    const card = cardFor(source);
    if (card) assign(card.querySelectorAll<HTMLElement>('[data-vt]'), 'vt', ev.viewTransition, 'ready');
  } else if (isParent(source, here)) {
    assign(document.querySelectorAll<HTMLElement>('[data-vt-hero]'), 'vtHero', ev.viewTransition, 'ready');
  }
});

export {};
