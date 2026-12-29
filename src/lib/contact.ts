import { CONTACT } from '../config/site';
import type { Lang } from '../i18n';

const GREETING: Record<Lang, string> = {
  en: "Hello Termitech, I'd like a quote for pest control.",
  ar: 'مرحباً تيرميتك، أود الحصول على عرض سعر لخدمات مكافحة الحشرات.',
};

/** wa.me deep link with an optional prefilled message. Opens the app on mobile, WhatsApp Web on desktop. */
export function waHref(lang: Lang, message?: string): string {
  const text = message ?? GREETING[lang];
  return `https://wa.me/${CONTACT.whatsapp}?text=${encodeURIComponent(text)}`;
}

/** Prefilled WhatsApp quote request for a specific service. */
export function waServiceHref(lang: Lang, serviceName: string): string {
  const text =
    lang === 'ar'
      ? `مرحباً تيرميتك، أود الحصول على عرض سعر لخدمة: ${serviceName}.`
      : `Hello Termitech, I'd like a quote for ${serviceName}.`;
  return waHref(lang, text);
}

export function mailHref(subject?: string): string {
  return `mailto:${CONTACT.email}${subject ? `?subject=${encodeURIComponent(subject)}` : ''}`;
}
