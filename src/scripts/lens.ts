/**
 * Inspection lens for the home page hero. Updates CSS custom properties only
 * (no layout work), pauses when off-screen, and respects reduced-motion settings.
 */
export function initLens() {
  document.querySelectorAll<HTMLElement>('[data-lens]').forEach((root) => {
    if (root.dataset.ready) return;
    root.dataset.ready = '1';
    setup(root);
  });
}

function setup(root: HTMLElement) {
  const stage = root.querySelector<HTMLElement>('[data-stage]')!;
  const stateEl = root.querySelector<HTMLElement>('[data-state]')!;
  const ring = root.querySelector<HTMLElement>('.ring')!;
  const clusters = JSON.parse(root.dataset.clusters ?? '[]') as [number, number, number, number][];
  const VW = 600;
  const VH = 680;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  const pos = { x: 0.417, y: 0.368 };
  const target = { ...pos };
  let userControl = false;
  let visible = false;
  let raf = 0;
  const started = performance.now();
  const IDLE_MS = 30000; // gentle drift stops after 30 s to save battery
  let idleUntil = started + IDLE_MS;
  let lastHit: boolean | null = null;

  const clamp = (v: number) => Math.min(0.97, Math.max(0.03, v));

  function render() {
    stage.style.setProperty('--x', `${(pos.x * 100).toFixed(2)}%`);
    stage.style.setProperty('--y', `${(pos.y * 100).toFixed(2)}%`);
    stage.style.setProperty('--fx', pos.x.toFixed(4));
    stage.style.setProperty('--fy', pos.y.toFixed(4));
    const vx = pos.x * VW;
    const vy = pos.y * VH;
    // Activity counts when a colony shows anywhere inside the lens, not only under its centre.
    // The visible radius in drawing units is the ring radius divided by the magnification.
    const mag = parseFloat(getComputedStyle(stage).getPropertyValue('--mag')) || 1;
    const seen = (ring.offsetWidth / 2 / mag) * (VW / (stage.clientWidth || VW)) * 0.6;
    const hit = clusters.some(([cx, cy, rx, ry]) => ((vx - cx) / (rx + seen)) ** 2 + ((vy - cy) / (ry + seen)) ** 2 <= 1);
    root.toggleAttribute('data-above', pos.y > 0.7);
    if (hit !== lastHit) {
      lastHit = hit;
      root.toggleAttribute('data-hit', hit);
      stateEl.textContent = (hit ? root.dataset.labelHit : root.dataset.labelScan) ?? '';
    }
  }

  function frame(now: number) {
    raf = 0;
    const idle = !userControl && !reduceMotion.matches && now < idleUntil;
    if (idle) {
      const t = (now - started) / 1000;
      target.x = 0.5 + 0.3 * Math.sin(t * 0.32);
      target.y = 0.5 + 0.32 * Math.sin(t * 0.21 + 1.1);
    }
    const ease = userControl ? 0.22 : 0.06;
    pos.x += (target.x - pos.x) * ease;
    pos.y += (target.y - pos.y) * ease;
    render();
    const settling = Math.abs(target.x - pos.x) > 0.0004 || Math.abs(target.y - pos.y) > 0.0004;
    if (visible && (idle || settling)) raf = requestAnimationFrame(frame);
  }

  function kick() {
    if (!raf && visible) raf = requestAnimationFrame(frame);
  }

  function aim(e: PointerEvent) {
    const rect = stage.getBoundingClientRect();
    target.x = clamp((e.clientX - rect.left) / rect.width);
    target.y = clamp((e.clientY - rect.top) / rect.height);
    userControl = true;
    kick();
  }

  stage.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'touch') aim(e);
  });
  stage.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'touch') aim(e);
  });
  stage.addEventListener('pointerleave', (e) => {
    if (e.pointerType !== 'touch') {
      userControl = false;
      idleUntil = performance.now() + IDLE_MS;
      kick();
    }
  });

  new IntersectionObserver(
    ([entry]) => {
      visible = entry.isIntersecting;
      if (visible) kick();
    },
    { threshold: 0.1 },
  ).observe(stage);

  render();
}
