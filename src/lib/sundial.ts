import { clock, frameAt, golden, hourAt, isDark, type Day } from './dial';

/* Plays the sundial: scrolling through the section moves the sun, and the bottle's shadow is the hand.
   The film is a row of pictures. Two of them are mixed while the page moves; when it stops, the film goes on
   to the nearest whole picture, so nothing stays double. */

const PIXELS = 1.5; // sharper than this only costs time
const FOLLOW = 110; // milliseconds the film takes to catch up with the page
const REST = 140; // milliseconds without scrolling before the film settles
const BOTTLE = 0.59; // where the bottle stands in the picture. Narrow screens keep it in view
const AT_ONCE = 6; // pictures loaded side by side

interface Film {
  day: Day;
  /** The hour on each frame. */
  frames: number[];
  urls: string[];
}

/** Runs until the returned function is called. The section needs a canvas, a [data-clock] and steps with data-from and data-to. */
export function startSundial(section: HTMLElement, { day, frames, urls }: Film): () => void {
  const canvas = section.querySelector('canvas')!;
  const context = canvas.getContext('2d');
  if (!context) return () => {};

  const label = section.querySelector<HTMLElement>('[data-clock]')!;
  const steps = [...section.querySelectorAll<HTMLElement>('[data-from]')].map((element) => ({
    element,
    from: Number(element.dataset.from),
    to: Number(element.dataset.to),
  }));
  const last = urls.length - 1;
  const pictures: (HTMLImageElement | undefined)[] = [];
  const stop = new AbortController();
  const frameOf = (scroll: number) => frameAt(hourAt(scroll, day), frames);

  let shown = 0; // the place in the film, 0 to 1
  let scrolled = -1;
  let movedAt = 0;
  let settled: number | undefined;
  let before = 0;
  let dirty = true;
  let near = false;
  let loading = false;
  let request = 0;

  async function load(i: number) {
    const picture = new Image();
    picture.src = urls[i];
    try {
      await picture.decode();
    } catch {
      return; // the nearest other picture takes its place
    }
    pictures[i] = picture;
    dirty = true;
  }

  /** Every eighth picture first, so the whole day is there early, then the rest. */
  async function loadAll() {
    if (loading) return;
    loading = true;
    const all = urls.map((_, i) => i);
    const order = [...new Set([...all.filter((i) => i % 8 === 0), last, ...all])];
    for (let i = 0; i < order.length && !stop.signal.aborted; i += AT_ONCE) {
      await Promise.all(order.slice(i, i + AT_ONCE).map(load));
    }
  }

  function nearest(i: number) {
    for (let d = 0; d <= last; d++) {
      const picture = pictures[i - d] ?? pictures[i + d];
      if (picture) return picture;
    }
  }

  /** The closest scroll position that shows one whole picture. */
  function restingPlace(scroll: number) {
    const frame = frameOf(scroll);
    const goal = Math.round(frame);
    if (Math.abs(frame - goal) < 0.01) return scroll;
    let a = Math.max(0, scroll - 0.03);
    let b = Math.min(1, scroll + 0.03);
    for (let i = 0; i < 24; i++) {
      const middle = (a + b) / 2;
      if (frameOf(middle) < goal) a = middle;
      else b = middle;
    }
    return b;
  }

  function paint(picture: HTMLImageElement, opacity: number) {
    const { width, height } = canvas;
    const scale = Math.max(width / picture.width, height / picture.height);
    const w = picture.width * scale;
    const h = picture.height * scale;
    const x = width > height ? (width - w) / 2 : Math.min(0, Math.max(width - w, width / 2 - BOTTLE * w));
    context!.globalAlpha = opacity;
    context!.drawImage(picture, x, (height - h) / 2, w, h);
  }

  function show() {
    const hour = hourAt(shown, day);
    const frame = frameOf(shown);
    const whole = Math.floor(frame);
    const picture = nearest(whole);
    if (picture) {
      paint(picture, 1);
      const next = pictures[whole + 1];
      if (next && frame > whole) paint(next, frame - whole);
      section.dataset.ready = '';
    }
    const text = clock(Math.round(hour * 12) / 12);
    if (label.textContent !== text) label.textContent = text;
    for (const { element, from, to } of steps) element.toggleAttribute('data-on', shown >= from && shown <= to);
    section.toggleAttribute('data-dark', isDark(hour));
    const light = golden(hour);
    if (light) section.dataset.golden = light;
    else delete section.dataset.golden;
  }

  function tick(time: number) {
    const passed = Math.min(100, time - before);
    before = time;
    const box = section.getBoundingClientRect();
    const scroll = Math.min(1, Math.max(0, -box.top / (box.height - innerHeight)));
    if (scroll !== scrolled) {
      scrolled = scroll;
      movedAt = time;
      settled = undefined;
    }
    const goal = time - movedAt > REST ? (settled ??= restingPlace(scroll)) : scroll;
    if (Math.abs(goal - shown) > 0.00005) {
      shown += (goal - shown) * (1 - Math.exp(-passed / FOLLOW));
      dirty = true;
    }
    if (dirty) {
      dirty = false;
      show();
    }
    request = near ? requestAnimationFrame(tick) : 0;
  }

  function resize() {
    const sharpness = Math.min(devicePixelRatio || 1, PIXELS);
    canvas.width = Math.round(canvas.clientWidth * sharpness);
    canvas.height = Math.round(canvas.clientHeight * sharpness);
    dirty = true;
  }

  // Nothing is loaded or drawn until the section is almost in view
  const watch = new IntersectionObserver(
    ([entry]) => {
      near = entry.isIntersecting;
      if (!near) return;
      void loadAll();
      if (!request) request = requestAnimationFrame(tick);
    },
    { rootMargin: '60% 0px' }
  );

  addEventListener('resize', resize, { signal: stop.signal });
  resize();
  show();
  watch.observe(section);

  return () => {
    near = false;
    stop.abort();
    watch.disconnect();
    cancelAnimationFrame(request);
    delete section.dataset.ready;
  };
}
