import { clock, frameAt, golden, hourAt, isDark, type Day } from './dial';

/* Plays the sundial: scrolling through the section moves the sun, and the bottle's shadow is the hand.
   The film is a row of pictures. Two of them are mixed while the page moves; when it stops, the film goes on
   to the nearest whole picture, so nothing stays double.
   A large picture takes 15 MB once it is unpacked, far too much for a whole film. So a small copy of every picture
   is kept ready, and only the pictures around the one on screen are unpacked at full size. */

const PIXELS = 2; // sharper than this only costs time
const FOLLOW = 110; // milliseconds the film takes to catch up with the page
const REST = 140; // milliseconds without scrolling before the film settles
const BOTTLE = 0.59; // where the bottle stands in the picture. Narrow screens keep it in view
const AT_ONCE = 6; // files loaded side by side
const COPY = 800; // pixels across, the small copies
const AHEAD = 3; // large pictures unpacked in the direction of the scroll, and one behind
const KEEP = 3; // large pictures further away than this are let go
const UNPACK = 3; // large pictures unpacked side by side
const CLEAR = 180; // milliseconds a large picture takes to fade in over its copy

interface Film {
  day: Day;
  /** The hour on each frame. */
  frames: number[];
  urls: string[];
}

interface Large {
  picture: ImageBitmap;
  since: number;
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
  const files: (Blob | undefined)[] = [];
  const copies: (ImageBitmap | undefined)[] = [];
  const large = new Map<number, Large>();
  const unpacking = new Set<number>();
  const stop = new AbortController();
  const frameOf = (scroll: number) => frameAt(hourAt(scroll, day), frames);

  let shown = 0; // the place in the film, 0 to 1
  let scrolled = -1;
  let forward = true;
  let movedAt = 0;
  let settled: number | undefined;
  let before = 0;
  let dirty = true;
  let near = false;
  let loading = false;
  let request = 0;

  async function load(i: number) {
    try {
      const answer = await fetch(urls[i], { signal: stop.signal, priority: 'low' });
      if (!answer.ok) return; // the nearest other picture takes its place
      const file = await answer.blob();
      const copy = await createImageBitmap(file, { resizeWidth: COPY, resizeQuality: 'medium' });
      if (stop.signal.aborted) return copy.close();
      files[i] = file;
      copies[i] = copy;
      dirty = true;
    } catch {
      // Left the page, or this browser cannot read the file. Then the still picture stays
    }
  }

  /** Every sixteenth picture first, so the whole day is there early, then the ones closest to the place on screen. */
  async function loadAll() {
    if (loading) return;
    loading = true;
    const first = urls.map((_, i) => i).filter((i) => i % 16 === 0 || i === last);
    const rest = new Set(urls.keys());
    const next = () => {
      const at = frameOf(shown);
      const i = first.shift() ?? [...rest].reduce((a, b) => (Math.abs(b - at) < Math.abs(a - at) ? b : a), Infinity);
      rest.delete(i);
      return i;
    };
    const worker = async () => {
      while (rest.size && !stop.signal.aborted) await load(next());
    };
    await Promise.all(Array.from({ length: AT_ONCE }, worker));
  }

  /** Unpacks the large pictures around the place on screen, nearest first, and lets the far ones go. */
  function sharpen(time: number) {
    const at = frameOf(shown);
    for (const [i, { picture }] of large) {
      if (Math.abs(i - at) <= KEEP) continue;
      picture.close();
      large.delete(i);
    }
    const way = forward ? 1 : -1;
    const here = forward ? Math.floor(at) : Math.ceil(at);
    for (let step = 0; step <= AHEAD + 1 && unpacking.size < UNPACK; step++) {
      const i = here + way * (step <= AHEAD ? step : -1);
      const file = files[i];
      if (!file || large.has(i) || unpacking.has(i)) continue;
      unpacking.add(i);
      createImageBitmap(file)
        .then((picture) => {
          if (stop.signal.aborted || !near) return picture.close();
          large.set(i, { picture, since: performance.now() });
          dirty = true;
        })
        .catch(() => {
          files[i] = undefined; // the small copy has to do
        })
        .finally(() => unpacking.delete(i));
    }
    // One more round while a large picture is still fading in
    for (const { since } of large.values()) if (time - since < CLEAR + 50) dirty = true;
  }

  function release() {
    for (const { picture } of large.values()) picture.close();
    large.clear();
  }

  function nearest(i: number) {
    for (let d = 0; d <= last; d++) {
      const copy = copies[i - d] ?? copies[i + d];
      if (copy) return copy;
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

  function paint(picture: ImageBitmap, opacity: number) {
    const { width, height } = canvas;
    const scale = Math.max(width / picture.width, height / picture.height);
    const w = picture.width * scale;
    const h = picture.height * scale;
    const x = width > height ? (width - w) / 2 : Math.min(0, Math.max(width - w, width / 2 - BOTTLE * w));
    context!.globalAlpha = opacity;
    context!.drawImage(picture, x, (height - h) / 2, w, h);
  }

  /** The small copy, and the large picture over it as soon as it is there. */
  function paintFrame(i: number, opacity: number, time: number) {
    const sharp = large.get(i);
    const clear = sharp ? Math.min(1, Math.max(0, time - sharp.since) / CLEAR) : 0;
    const copy = clear < 1 ? (copies[i] ?? (opacity === 1 ? nearest(i) : undefined)) : undefined;
    if (copy) paint(copy, opacity);
    if (sharp) paint(sharp.picture, opacity * (copy ? clear : 1));
    return Boolean(copy || sharp);
  }

  function show(time: number) {
    const hour = hourAt(shown, day);
    const frame = frameOf(shown);
    const whole = Math.floor(frame + 0.001);
    if (paintFrame(whole, 1, time)) {
      if (frame - whole > 0.001) paintFrame(whole + 1, frame - whole, time);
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
      forward = scroll > scrolled;
      scrolled = scroll;
      movedAt = time;
      settled = undefined;
    }
    const goal = time - movedAt > REST ? (settled ??= restingPlace(scroll)) : scroll;
    if (Math.abs(goal - shown) > 0.00005) {
      shown += (goal - shown) * (1 - Math.exp(-passed / FOLLOW));
      dirty = true;
    }
    sharpen(time);
    if (dirty) {
      dirty = false;
      show(time);
    }
    request = near ? requestAnimationFrame(tick) : 0;
  }

  function resize() {
    const sharpness = Math.min(devicePixelRatio || 1, PIXELS);
    canvas.width = Math.round(canvas.clientWidth * sharpness);
    canvas.height = Math.round(canvas.clientHeight * sharpness);
    context!.imageSmoothingQuality = 'high'; // a new size resets it
    dirty = true;
  }

  // Nothing is loaded or drawn until the section is almost in view
  const watch = new IntersectionObserver(
    ([entry]) => {
      near = entry.isIntersecting;
      if (!near) return release();
      void loadAll();
      if (!request) request = requestAnimationFrame(tick);
    },
    { rootMargin: '60% 0px' }
  );

  addEventListener('resize', resize, { signal: stop.signal });
  resize();
  show(0);
  watch.observe(section);

  return () => {
    near = false;
    stop.abort();
    watch.disconnect();
    cancelAnimationFrame(request);
    release();
    for (const copy of copies) copy?.close();
    delete section.dataset.ready;
  };
}
