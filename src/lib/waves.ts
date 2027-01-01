/* Karlisle wave relief: plain paper with irregular waves carved into it.
   The carving slowly rises under the pointer and slowly sinks back. The waves themselves never move.
   Patches also appear by themselves, one after another, each in a new place and away from the pointer.
   One fixed canvas sits behind the page and shows through every section with the class "paper".
   Words with the class "flat" always sit on plain paper. Cut-out bottles carry data-cutout. */

const MAX_FLATS = 16;
const CELL = 14; // size in pixels of one square of the "how raised is the paper" grid
const RADIUS = 105; // reach of the pointer in pixels
const RISE = 0.32; // seconds
const SINK = 1.15; // seconds
const EVERY = [1.5, 2.4]; // seconds between patches that appear by themselves
const SHOWN = 3.4; // seconds a patch is held up
const PATCH = 150; // size of a patch in pixels

const VERTEX = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const FRAGMENT = `
precision highp float;
#define DEPTH 2.7   /* how deep the carving is */
uniform vec2 size; uniform float dpr, scroll, idle; uniform sampler2D raised;
uniform vec4 flats[${MAX_FLATS}];   /* center and half size of text to keep flat */
float grain(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
/* a groove's width depends on how fast "lane" grows, so no two are alike */
float relief(vec2 px){
  vec2 q = vec2(px.x, px.y + scroll) / 300.;
  float x = q.x, y = q.y;
  x += .20*sin(2.3*y + 1.5*sin(.9*q.x + .4)) + .085*sin(4.9*y + 1.9*sin(1.4*q.x + 2.)) + .035*sin(8.3*y + 2.4*q.x);
  float lane = 6.1*x + .78*sin(1.9*x + .45*y + .7) + .52*sin(4.3*x - .6*y + 2.1) + .20*sin(9.7*x + .8*y);
  return pow(.5 - .5*cos(6.28318*lane), .78);
}
void main(){
  vec2 px = vec2(gl_FragCoord.x, size.y*dpr - gl_FragCoord.y) / dpr, w = vec2(px.x, px.y + scroll) / 620.;
  float rest = .5 + .5*sin(1.7*w.x + 1.3*sin(1.1*w.y) + 2.2)*cos(1.25*w.y - .7*w.x);
  float amount = max(smoothstep(0., 1., texture2D(raised, px/size).r), smoothstep(.36, .95, rest)*idle);
  for (int i=0; i<${MAX_FLATS}; i++){
    vec4 f = flats[i]; if (f.z <= 0.) continue;
    vec2 b = abs(px - f.xy) - f.zw; amount *= smoothstep(0., 64., length(max(b, 0.)) + min(max(b.x,b.y), 0.));
  }
  float e = .9, h = relief(px);
  vec2 slope = vec2(relief(px + vec2(e,0.)) - h, relief(px + vec2(0.,e)) - h) / e * amount * DEPTH;
  vec3 l = normalize(vec3(-.58, -.52, .80));
  float light = dot(normalize(vec3(-slope, 1.)), l) / l.z;
  float shade = 1. + (light - 1.)*.36 - .04*amount*(1. - h);
  vec3 c = vec3(.953,.945,.925) * shade; c = mix(c, c*vec3(1.,.985,.955), clamp((1. - shade)*1.8, 0., 1.));
  gl_FragColor = vec4(c + (grain(floor(px*1.5)) - .5)*.011, 1.);
}`;

type Point = { x: number; y: number };
type Box = { left: number; right: number; top: number; bottom: number };
type Patch = Point & { dx: number; dy: number; size: number; age: number };

function compile(gl: WebGLRenderingContext) {
  const program = gl.createProgram();
  for (const [type, code] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, code);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  return gl.getProgramParameter(program, gl.LINK_STATUS) ? program : null;
}

/** Draws the waves on the canvas until the returned function is called. */
export function startWaves(canvas: HTMLCanvasElement): () => void {
  const root = document.documentElement;
  const gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' });
  const program = gl && compile(gl);
  if (!gl || !program) {
    root.dataset.waves = 'off';
    return () => {};
  }

  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const corner = gl.getAttribLocation(program, 'p');
  gl.enableVertexAttribArray(corner);
  gl.vertexAttribPointer(corner, 2, gl.FLOAT, false, 0, 0);
  const uniform = (name: string) => gl.getUniformLocation(program, name);
  const U = { size: uniform('size'), dpr: uniform('dpr'), scroll: uniform('scroll'), idle: uniform('idle'), flats: uniform('flats') };
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);

  // Live lists: they follow along when another page opens
  const papers = document.getElementsByClassName('paper');
  const flats = document.getElementsByClassName('flat');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const stop = new AbortController();

  let W = 0, H = 0, dpr = 1, cols = 0, rows = 0;
  let touched = new Float32Array(), raised = new Float32Array(), bytes = new Uint8Array();
  let pointer: Point | null = null, lastScroll = scrollY, carry = 0;
  let patches: Patch[] = [], recent: Point[] = [];
  let before = 0, frame = 0, timer = 0;
  const boxes = new Float32Array(MAX_FLATS * 4);

  function resize() {
    W = innerWidth;
    H = innerHeight;
    dpr = Math.min(devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    gl!.viewport(0, 0, canvas.width, canvas.height);
    cols = Math.ceil(W / CELL);
    rows = Math.ceil(H / CELL);
    touched = new Float32Array(cols * rows);
    raised = new Float32Array(cols * rows);
    bytes = new Uint8Array(cols * rows);
  }

  function press(x: number, y: number, radius = RADIUS, strength = 1) {
    const cx = (x / W) * cols - 0.5, cy = (y / H) * rows - 0.5, r = radius / CELL, reach = r * 2.2;
    for (let j = Math.max(0, Math.floor(cy - reach)); j <= Math.min(rows - 1, cy + reach); j++)
      for (let i = Math.max(0, Math.floor(cx - reach)); i <= Math.min(cols - 1, cx + reach); i++) {
        const v = strength * Math.exp(-((i - cx) ** 2 + (j - cy) ** 2) / (r * r)), k = j * cols + i;
        if (v > touched[k]) touched[k] = v;
      }
  }

  function touch(x: number, y: number) {
    if (still.matches) return;
    const from = pointer ?? { x, y }, n = Math.max(1, Math.ceil(Math.hypot(x - from.x, y - from.y) / 40));
    for (let i = 1; i <= n; i++) press(from.x + ((x - from.x) * i) / n, from.y + ((y - from.y) * i) / n);
    pointer = { x, y };
    start();
  }

  function release() {
    pointer = null;
    start();
  }

  const inside = (r: Box, x: number, y: number, gap: number) =>
    x > r.left - gap && x < r.right + gap && y > r.top - gap && y < r.bottom + gap;

  /** Text, pictures and bottles, which would hide a patch. */
  function covered(): Box[] {
    const list: Box[] = [...flats, ...document.querySelectorAll('header, main img')]
      .filter((el) => !el.closest('[data-cutout]'))
      .map((el) => el.getBoundingClientRect());
    for (const el of document.querySelectorAll('main [data-cutout]')) { // only the glass itself
      const b = el.getBoundingClientRect();
      list.push({ left: b.left + b.width * 0.21, right: b.left + b.width * 0.63, top: b.top + b.height * 0.22, bottom: b.top + b.height * 0.78 });
    }
    return list;
  }

  function findSpot(): Point | null {
    const open = [...papers].map((el) => el.getBoundingClientRect()).filter((r) => Math.min(r.bottom, H) - Math.max(r.top, 0) > 90);
    if (!open.length) return null;
    const hidden = covered();
    for (let i = 0; i < 360; i++) {
      const ease = i < 120 ? 1 : i < 240 ? 0.55 : 0.3; // when little paper is free, accept a tighter place
      const r = open[Math.floor(Math.random() * open.length)], top = Math.max(r.top, 0), bottom = Math.min(r.bottom, H);
      const x = W * (0.03 + 0.94 * Math.random()), y = top + (bottom - top) * (0.05 + 0.9 * Math.random());
      if (hidden.some((h) => inside(h, x, y, (W < 700 ? 14 : 44) * ease))) continue;
      if (pointer && Math.hypot(x - pointer.x, y - pointer.y) < 280 * ease) continue;
      if (recent.some((s) => Math.hypot(x - s.x, y - s.y) < Math.min(W, H) * 0.36 * ease)) continue; // never the same place twice in a row
      return { x, y };
    }
    return null;
  }

  function appear() {
    timer = window.setTimeout(appear, (EVERY[0] + (EVERY[1] - EVERY[0]) * Math.random()) * 1000);
    if (still.matches || document.hidden || document.querySelector('dialog[open]')) return;
    const spot = findSpot();
    if (!spot) return;
    recent = [spot, ...recent].slice(0, 3);
    // two overlapping circles, so its outline is never a plain disc
    const turn = Math.random() * 6.283, size = Math.min(PATCH, W * 0.3);
    patches.push({ x: spot.x, y: spot.y + scrollY, dx: Math.cos(turn) * size * 0.66, dy: Math.sin(turn) * size * 0.66, size, age: 0 });
    start();
  }

  /** Keeps raised paper attached to the page while it scrolls. */
  function follow(dy: number) {
    carry += (dy / H) * rows;
    const s = Math.trunc(carry);
    if (!s) return;
    carry -= s;
    for (const map of [touched, raised]) {
      if (Math.abs(s) >= rows) map.fill(0);
      else if (s > 0) {
        map.copyWithin(0, s * cols);
        map.fill(0, (rows - s) * cols);
      } else {
        map.copyWithin(-s * cols, 0, (rows + s) * cols);
        map.fill(0, 0, -s * cols);
      }
    }
  }

  function draw(now: number) {
    const dt = Math.min(0.05, (now - before) / 1000 || 0), moved = scrollY - lastScroll;
    before = now;
    lastScroll = scrollY;
    follow(moved);
    if (pointer) press(pointer.x, pointer.y); // stays raised while the pointer rests
    for (const p of patches) {
      p.age += dt;
      const up = Math.min(1, p.age / 1.6), s = 0.8 * up * up * (3 - 2 * up), y = p.y - scrollY;
      press(p.x, y, p.size, s);
      press(p.x + p.dx, y + p.dy, p.size * 0.78, s * 0.9);
    }
    patches = patches.filter((p) => p.age < SHOWN);

    const sink = Math.exp(-dt / SINK), rise = 1 - Math.exp(-dt / RISE);
    let change = 0;
    for (let i = 0; i < raised.length; i++) {
      const step = (touched[i] - raised[i]) * rise;
      raised[i] += step;
      touched[i] *= sink;
      bytes[i] = raised[i] * 255;
      change = Math.max(change, Math.abs(touched[i] - raised[i]) * (pointer ? 0.02 : 1), Math.abs(step));
    }

    const visible = [...papers].some((el) => {
      const r = el.getBoundingClientRect();
      return r.bottom > 0 && r.top < H;
    });
    if (visible) {
      gl!.texImage2D(gl!.TEXTURE_2D, 0, gl!.LUMINANCE, cols, rows, 0, gl!.LUMINANCE, gl!.UNSIGNED_BYTE, bytes);
      boxes.fill(0);
      let k = 0;
      for (const el of flats) {
        const r = el.getBoundingClientRect();
        if (r.bottom < -80 || r.top > H + 80 || !r.width || k >= MAX_FLATS) continue;
        boxes.set([r.left + r.width / 2, r.top + r.height / 2, r.width / 2, r.height / 2], 4 * k++);
      }
      gl!.uniform2f(U.size, W, H);
      gl!.uniform1f(U.dpr, dpr);
      gl!.uniform1f(U.scroll, scrollY);
      gl!.uniform1f(U.idle, still.matches ? 0.4 : 0); // less motion: a few faint waves that are always there
      gl!.uniform4fv(U.flats, boxes);
      gl!.drawArrays(gl!.TRIANGLES, 0, 3);
      root.dataset.waves = 'on';
    }
    frame = change > 0.0015 || moved || patches.length ? requestAnimationFrame(draw) : 0; // nothing left to move, so rest
  }

  function start() {
    if (frame) return;
    before = performance.now();
    frame = requestAnimationFrame(draw);
  }

  const passive = { passive: true, signal: stop.signal };
  addEventListener('pointermove', (e) => { if (e.pointerType !== 'touch') touch(e.clientX, e.clientY); }, passive);
  root.addEventListener('pointerleave', release, passive);
  addEventListener('touchmove', (e) => { const t = e.touches[0]; if (t) touch(t.clientX, t.clientY); }, passive);
  addEventListener('touchend', release, passive);
  addEventListener('touchcancel', release, passive);
  addEventListener('scroll', start, passive);
  addEventListener('resize', () => { resize(); start(); }, passive);
  still.addEventListener('change', () => { patches = []; touched.fill(0); release(); }, passive);
  canvas.addEventListener('webglcontextlost', () => { root.dataset.waves = 'off'; }, passive);
  document.fonts.ready.then(() => { if (!stop.signal.aborted) start(); });
  // Words that arrive later (another page, a longer story) flatten the paper under them
  const watch = new MutationObserver(start);
  watch.observe(document.body, { childList: true, subtree: true });

  resize();
  start();
  timer = window.setTimeout(appear, 900);

  return () => {
    stop.abort();
    watch.disconnect();
    clearTimeout(timer);
    cancelAnimationFrame(frame);
    delete root.dataset.waves; // hidden until the next canvas has drawn something
  };
}
