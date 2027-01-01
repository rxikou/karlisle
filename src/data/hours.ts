import type { Slug } from '@/data/perfumes';
import type { Day } from '@/lib/dial';

export interface Hours extends Day {
  /** Why this hour. */
  why: string;
  /** When the last note is there. */
  later: string;
  /** Said on the way there, while it is still the wrong time. */
  waiting: readonly [Wait, Wait];
}

interface Wait {
  title: string;
  text: string;
}

/** When to wear each perfume. The films in public/film show exactly these hours; design/notesfilm.py draws them. */
export const hours: Record<Slug, Hours> = {
  ilocos: {
    from: 8,
    best: 17.5,
    to: 23,
    why: 'An hour before sunset, when the light turns gold.',
    later: 'Into the evening',
    waiting: [
      { title: 'Too early', text: 'The light is still cool. Ilocos can wait.' },
      { title: 'Too bright', text: 'At noon the shadows are short and rum is the wrong idea.' },
    ],
  },
  elemi: {
    from: 14,
    best: 20,
    to: 26,
    why: 'After dark, when the house goes quiet.',
    later: 'Deep in the night',
    waiting: [
      { title: 'Too early', text: 'The afternoon is still loud. Elemi can wait.' },
      { title: 'Nearly', text: 'The sun is on its way down. Light the lamps first.' },
    ],
  },
  'ylang-sunrise': {
    from: 1.5,
    best: 5.5,
    to: 11.5,
    why: 'Before the sun is up, while the air is still cool.',
    later: 'By late morning',
    waiting: [
      { title: 'Too early', text: 'Only the moon is up. Ylang Sunrise can wait.' },
      { title: 'Nearly', text: 'The sky is still dark. Sleep a little longer.' },
    ],
  },
  'burgos-st': {
    from: 16,
    best: 22,
    to: 28,
    why: 'Late, when the rain has just stopped.',
    later: 'Until the early morning',
    waiting: [
      { title: 'Too bright', text: 'The pavement is still dry. Burgos St. can wait.' },
      { title: 'Nearly', text: 'The street lamps are coming on. Wait for the rain.' },
    ],
  },
  dalayap: {
    from: 4.5,
    best: 8,
    to: 14.5,
    why: 'On a bright morning, with the windows open.',
    later: 'Into the afternoon',
    waiting: [
      { title: 'Too early', text: 'The kitchen is still dark. Dalayap can wait.' },
      { title: 'Nearly', text: 'The sun is just up. Open the windows first.' },
    ],
  },
  saresa: {
    from: 8.5,
    best: 15,
    to: 21,
    why: 'In the middle of a warm afternoon.',
    later: 'Into the evening',
    waiting: [
      { title: 'Too early', text: 'School has only just started. Saresa can wait.' },
      { title: 'Not yet', text: 'The berries need a few more hours of sun.' },
    ],
  },
};

const every = (step: number, from: number, to: number) =>
  Array.from({ length: Math.round((to - from) / step) + 1 }, (_, i) => from + i * step);

/** The hour shown on each frame of the film, in order. */
export function filmHours(slug: Slug): number[] {
  const { from, to } = hours[slug];
  // Ilocos was drawn first, with fewer frames after dark
  if (slug === 'ilocos') return [...every(0.25, 8, 18.25), ...every(0.375, 18.5, 23)];
  return every(0.25, from, to);
}

export const frameUrl = (slug: Slug, frame: number) => `/film/${slug}/${String(frame).padStart(2, '0')}.webp`;
