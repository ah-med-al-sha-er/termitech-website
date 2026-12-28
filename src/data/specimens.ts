import termite from '../assets/specimens/termite.svg?raw';
import cockroach from '../assets/specimens/cockroach.svg?raw';
import ant from '../assets/specimens/ant.svg?raw';
import bedBug from '../assets/specimens/bed-bug.svg?raw';
import mosquito from '../assets/specimens/mosquito.svg?raw';
import houseFly from '../assets/specimens/house-fly.svg?raw';
import wasp from '../assets/specimens/wasp.svg?raw';
import rat from '../assets/specimens/rat.svg?raw';
import snake from '../assets/specimens/snake.svg?raw';
import gecko from '../assets/specimens/gecko.svg?raw';
import pigeon from '../assets/specimens/pigeon.svg?raw';

/** Bespoke specimen-plate illustrations (240 × 240, line art with red identification markers). */
export const SPECIMENS = {
  termite,
  cockroach,
  ant,
  'bed-bug': bedBug,
  mosquito,
  'house-fly': houseFly,
  wasp,
  rat,
  snake,
  gecko,
  pigeon,
} as const;

export type SpecimenName = keyof typeof SPECIMENS;
