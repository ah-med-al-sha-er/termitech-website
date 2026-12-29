/**
 * Internationalisation helpers.
 * English lives at the site root (/about/), Arabic under /ar/ (/ar/about/).
 * Every page knows its English "route" and derives the Arabic one from it.
 */

export const LANGS = ['en', 'ar'] as const;
export type Lang = (typeof LANGS)[number];

/** A value that exists in both languages. */
export type L<T = string> = Record<Lang, T>;

export const dir = (lang: Lang) => (lang === 'ar' ? 'rtl' : 'ltr');
export const other = (lang: Lang): Lang => (lang === 'ar' ? 'en' : 'ar');

/** Build a localised path from an English route, e.g. href('ar', '/services/') → '/ar/services/' */
export function href(lang: Lang, route: string): string {
  const clean = route.startsWith('/') ? route : `/${route}`;
  const [path, hash = ''] = clean.split('#');
  const withSlash = path.endsWith('/') ? path : `${path}/`;
  const localised = lang === 'ar' ? (withSlash === '/' ? '/ar/' : `/ar${withSlash}`) : withSlash;
  return hash ? `${localised}#${hash}` : localised;
}

export const EMIRATES: { id: string; name: L }[] = [
  { id: 'dubai', name: { en: 'Dubai', ar: 'دبي' } },
  { id: 'abuDhabi', name: { en: 'Abu Dhabi', ar: 'أبوظبي' } },
  { id: 'sharjah', name: { en: 'Sharjah', ar: 'الشارقة' } },
  { id: 'ajman', name: { en: 'Ajman', ar: 'عجمان' } },
  { id: 'ummAlQuwain', name: { en: 'Umm Al Quwain', ar: 'أم القيوين' } },
  { id: 'rasAlKhaimah', name: { en: 'Ras Al Khaimah', ar: 'رأس الخيمة' } },
  { id: 'fujairah', name: { en: 'Fujairah', ar: 'الفجيرة' } },
];

/** Interface text used across components. Page-specific copy lives in each view. */
export const ui = {
  en: {
    brand: 'Termitech Pest Control',
    legalName: 'Termitech Pest Control L.L.C',
    skip: 'Skip to content',
    nav: {
      home: 'Home',
      services: 'Services',
      guide: 'Pest guide',
      business: 'For business',
      about: 'About',
      faq: 'FAQ',
      contact: 'Contact',
    },
    menu: 'Menu',
    close: 'Close',
    mainNav: 'Main',
    switchTo: 'Arabic version',
    cta: {
      book: 'Request a quote',
      whatsapp: 'WhatsApp us',
      call: 'Call',
      callUs: 'Call us',
      email: 'Email us',
      allServices: 'All services',
      openGuide: 'Open the pest guide',
      requestProposal: 'Request a proposal',
    },
    bar: { call: 'Call', whatsapp: 'WhatsApp', book: 'Request a quote' },
    quote: 'We price each job individually, usually after a short inspection.',
    aud: { home: 'Homes', business: 'Businesses', construction: 'Construction' },
    footer: {
      services: 'Services',
      company: 'Company',
      contact: 'Contact',
      licensed: 'Licensed in Dubai, Abu Dhabi and Sharjah',
      intro: 'Termite and pest control in the UAE since 1996.',
      rights: 'All rights reserved.',
      privacy: 'Privacy policy',
      terms: 'Terms of use',
      office: 'Office',
      whatsapp: 'WhatsApp',
      addressLabel: 'Address',
      email: 'Email',
      address: 'Al Shaibani Building, Hor Al Anz East, Dubai · P.O. Box 92966',
    },
    breadcrumb: 'Breadcrumb',
    related: 'Related services',
    signs: 'Signs to look for',
    inGuide: (name: string) => `${name} in the pest guide`,
    back: { services: 'All services', guide: 'Pest guide' },
    identify: 'How to identify',
  },
  ar: {
    brand: 'تيرميتك لمكافحة الحشرات',
    legalName: 'تيرميتك لمكافحة الحشرات ذ.م.م',
    skip: 'تخطَّ إلى المحتوى',
    nav: {
      home: 'الرئيسية',
      services: 'الخدمات',
      guide: 'دليل الآفات',
      business: 'لقطاع الأعمال',
      about: 'من نحن',
      faq: 'الأسئلة الشائعة',
      contact: 'تواصل معنا',
    },
    menu: 'القائمة',
    close: 'إغلاق',
    mainNav: 'الرئيسية',
    switchTo: 'English version',
    cta: {
      book: 'اطلب عرض سعر',
      whatsapp: 'راسلنا عبر واتساب',
      call: 'اتصال',
      callUs: 'اتصل بنا',
      email: 'راسلنا بالبريد',
      allServices: 'جميع الخدمات',
      openGuide: 'تصفّح دليل الآفات',
      requestProposal: 'اطلب عرضاً',
    },
    bar: { call: 'اتصال', whatsapp: 'واتساب', book: 'اطلب عرض سعر' },
    quote: 'نُعدّ عرض السعر لكل عمل على حدة، وغالباً بعد معاينة قصيرة.',
    aud: { home: 'المنازل', business: 'المنشآت', construction: 'مشاريع البناء' },
    footer: {
      services: 'الخدمات',
      company: 'الشركة',
      contact: 'تواصل معنا',
      licensed: 'مرخّصة في دبي وأبوظبي والشارقة',
      intro: 'مكافحة الحشرات والنمل الأبيض في الإمارات منذ عام 1996.',
      rights: 'جميع الحقوق محفوظة.',
      privacy: 'سياسة الخصوصية',
      terms: 'شروط الاستخدام',
      office: 'المكتب',
      whatsapp: 'واتساب',
      addressLabel: 'العنوان',
      email: 'البريد الإلكتروني',
      address: 'مبنى الشيباني، هور العنز شرق، دبي · ص.ب. 92966',
    },
    breadcrumb: 'مسار التنقل',
    related: 'خدمات ذات صلة',
    signs: 'علامات الإصابة',
    inGuide: (name: string) => `${name} في دليل الآفات`,
    back: { services: 'جميع الخدمات', guide: 'دليل الآفات' },
    identify: 'طرق التعرّف',
  },
} as const;

export type UI = (typeof ui)['en'];
export const t = (lang: Lang) => ui[lang] as unknown as UI;
