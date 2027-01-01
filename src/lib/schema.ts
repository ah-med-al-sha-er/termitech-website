import { SITE_URL, CONTACT, COMPANY } from '../config/site';
import { href, type Lang } from '../i18n';
import { SERVICES } from '../data/services';

/** Phone numbers as plain text (the site displays them with non-breaking spaces). */
const tel = (s: string) => s.replace(/\u00a0/g, ' ');

/** Where the services are offered, for the business and for each service. */
export const AREA_SERVED = [
  { '@type': 'City', name: 'Dubai' },
  { '@type': 'City', name: 'Abu Dhabi' },
  { '@type': 'City', name: 'Sharjah' },
  { '@type': 'Country', name: 'United Arab Emirates' },
];

/** The business as a short node, for pages that refer to it (services). */
export function providerNode(lang: Lang) {
  return {
    '@type': 'LocalBusiness',
    '@id': `${SITE_URL}/#business`,
    name: lang === 'ar' ? 'تيرميتك لمكافحة الحشرات ذ.م.م' : 'Termitech Pest Control L.L.C',
    url: new URL(href(lang, '/'), SITE_URL).href,
    telephone: tel(CONTACT.office.intl),
  };
}

/** schema.org LocalBusiness description used on the home and contact pages. */
export function businessSchema(lang: Lang) {
  return {
    '@context': 'https://schema.org',
    '@type': 'LocalBusiness',
    '@id': `${SITE_URL}/#business`,
    name: lang === 'ar' ? 'تيرميتك لمكافحة الحشرات ذ.م.م' : 'Termitech Pest Control L.L.C',
    alternateName: lang === 'ar' ? 'Termitech Pest Control L.L.C' : 'تيرميتك لمكافحة الحشرات ذ.م.م',
    url: new URL(href(lang, '/'), SITE_URL).href,
    logo: `${SITE_URL}/icon-512.png`,
    image: `${SITE_URL}/og/termitech-${lang}.png`,
    description:
      lang === 'ar'
        ? 'مكافحة الحشرات والنمل الأبيض في الإمارات منذ عام 1996، بترخيص في دبي وأبوظبي والشارقة.'
        : 'Termite and pest control in the UAE since 1996, licensed in Dubai, Abu Dhabi and Sharjah.',
    slogan: 'Serving your tomorrow',
    telephone: tel(CONTACT.office.intl),
    faxNumber: tel(CONTACT.fax.intl),
    email: CONTACT.email,
    foundingDate: String(COMPANY.founded),
    address: {
      '@type': 'PostalAddress',
      streetAddress: lang === 'ar' ? 'م05، مبنى الشيباني، شارع 26C، هور العنز شرق' : 'M05, Al Shaibani Building, 26C Street, Hor Al Anz East',
      addressLocality: 'Dubai',
      postOfficeBoxNumber: CONTACT.poBox,
      addressCountry: 'AE',
    },
    geo: { '@type': 'GeoCoordinates', latitude: CONTACT.geo.lat, longitude: CONTACT.geo.lng },
    hasMap: CONTACT.mapsUrl,
    openingHoursSpecification: {
      '@type': 'OpeningHoursSpecification',
      dayOfWeek: CONTACT.hours.days,
      opens: CONTACT.hours.opens,
      closes: CONTACT.hours.closes,
    },
    areaServed: AREA_SERVED,
    hasCredential: {
      '@type': 'EducationalOccupationalCredential',
      credentialCategory: 'license',
      name: lang === 'ar' ? 'ترخيص مكافحة الحشرات والنمل الأبيض' : 'Licence for general pest control and termite control',
      recognizedBy: { '@type': 'GovernmentOrganization', name: lang === 'ar' ? 'بلدية دبي' : 'Dubai Municipality', url: 'https://www.dm.gov.ae/' },
    },
    contactPoint: [
      {
        '@type': 'ContactPoint',
        contactType: 'sales',
        telephone: tel(CONTACT.office.intl),
        email: CONTACT.email,
        availableLanguage: ['English', 'Arabic'],
      },
      {
        '@type': 'ContactPoint',
        contactType: 'customer service',
        name: 'WhatsApp',
        telephone: tel(CONTACT.whatsappLine.intl),
        url: `https://wa.me/${CONTACT.whatsapp}`,
        availableLanguage: ['English', 'Arabic'],
      },
    ],
    knowsAbout: ['Termite control', 'Pest control', 'Rodent control', 'Bed bug treatment', 'Bird control'],
    hasOfferCatalog: {
      '@type': 'OfferCatalog',
      name: lang === 'ar' ? 'خدماتنا' : 'Services',
      itemListElement: SERVICES.map((s) => ({
        '@type': 'Offer',
        itemOffered: { '@type': 'Service', name: s.name[lang], url: new URL(href(lang, `/services/${s.slug}/`), SITE_URL).href },
      })),
    },
  };
}

/** Gives Google the site name to show above search results (home pages only). */
export function websiteSchema(lang: Lang) {
  return {
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    '@id': `${SITE_URL}/#website`,
    name: 'Termitech',
    alternateName: ['Termitech Pest Control', 'تيرميتك لمكافحة الحشرات'],
    url: `${SITE_URL}/`,
    inLanguage: lang,
    publisher: { '@id': `${SITE_URL}/#business` },
  };
}

export function breadcrumbSchema(items: { name: string; path: string }[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((it, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: it.name,
      item: new URL(it.path, SITE_URL).href,
    })),
  };
}
