/**
 * CLIENT LOGOS (optional) — shown on the home page when FEATURES.showClientLogos is true
 * and this list is not empty. Only add logos you have written permission to display.
 * Put files in src/assets/clients/ and import them here, e.g.:
 *
 *   import emaar from '../assets/clients/emaar.svg';
 *   export const CLIENTS = [{ name: 'Emaar', logo: emaar }];
 */
import type { ImageMetadata } from 'astro';

export const CLIENTS: { name: string; logo: ImageMetadata }[] = [];
