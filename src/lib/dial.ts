/* The time of day on a perfume page. Hours are decimal: 17.5 is 5:30 PM, and 26 is 2 AM the next morning. */

export interface Day {
  /** Where the film starts, the perfume's own hour, and where the film ends. */
  from: number;
  best: number;
  to: number;
}

const DAY = 24;
const clamp = (x: number) => Math.min(1, Math.max(0, x));

/** 17.5 becomes 5:30 PM. */
export function clock(hour: number): string {
  const minutes = ((Math.round(hour * 60) % (DAY * 60)) + DAY * 60) % (DAY * 60);
  const h = Math.floor(minutes / 60);
  return `${((h + 11) % 12) + 1}:${String(minutes % 60).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`;
}

/** Compares the visitor's own clock with the perfume's hour. */
export function untilBest(now: number, best: number): string {
  const wait = (((best - now) % DAY) + DAY) % DAY;
  const hours = Math.round(wait);
  const then =
    wait < 0.75 || wait > 23
      ? 'This is its moment.'
      : hours <= 1
        ? 'Its hour is about an hour away.'
        : `Its hour comes in ${hours} hours.`;
  return `It is ${clock(now)} where you are. ${then}`;
}

/** Scroll position in the section, 0 to 1, to the time of day. It waits at the perfume's own hour. */
export function hourAt(scroll: number, { from, best, to }: Day): number {
  const before = (part: number) => from + part * (best - from);
  const after = (part: number) => best + part * (to - best);
  const keys: [number, number][] = [
    [0, from],
    [0.06, before(0.04)],
    [0.16, before(0.4)],
    [0.22, before(0.46)],
    [0.34, best],
    [0.5, best],
    [0.6, after(0.13)],
    [0.74, after(0.38)],
    [1, to],
  ];
  const p = clamp(scroll);
  const i = Math.max(1, keys.findIndex(([at]) => at >= p));
  const [[a, u], [b, v]] = [keys[i - 1], keys[i]];
  const x = clamp((p - a) / (b - a));
  return u + (v - u) * x * x * (3 - 2 * x);
}

/** The place of an hour in the list of frames. 3.4 is between frames 3 and 4. */
export function frameAt(hour: number, frames: readonly number[]): number {
  const i = frames.findIndex((frame) => frame >= hour - 1e-6);
  if (i < 0) return frames.length - 1;
  if (i === 0) return 0;
  return i - Math.max(0, frames[i] - hour) / (frames[i] - frames[i - 1]);
}

/** The words turn white while the paper is dark. */
export const isDark = (hour: number) => {
  const h = ((hour % DAY) + DAY) % DAY;
  return h > 18.05 || h < 5.95;
};

/** When the sun is low and golden, or nothing. */
export const golden = (hour: number) => {
  const h = ((hour % DAY) + DAY) % DAY;
  return isDark(hour) ? undefined : h > 14.5 ? 'afternoon' : h < 7.5 ? 'morning' : undefined;
};
