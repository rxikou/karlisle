/* Karlisle wave relief: plain paper with irregular waves carved into it.
   The carving slowly rises under the pointer and slowly sinks back. The waves themselves never move.
   Patches also appear by themselves, one after another, each in a new place and away from the pointer.
   One fixed canvas sits behind the page and shows through every .paper section. No library. */
(() => {
  const canvas = document.querySelector('#waves');
  const papers = [...document.querySelectorAll('.paper')];
  const flats = [...document.querySelectorAll('[data-flat]')];
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const MAX_FLATS = 16, CELL = 14; // CELL: size in pixels of one square of the "how raised is the paper" grid
  const RADIUS = 105, RISE = .32, SINK = 1.15; // reach of the pointer in pixels, then seconds
  const EVERY = [1.5, 2.4], SHOWN = 3.4, PATCH = 150; // patches that appear by themselves: seconds between them, how long each is held up, and size in pixels
  const gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' });
  if (!gl) { document.documentElement.classList.add('no-waves'); return; }

  const vertex = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  const fragment = `
  precision highp float;
  #define DEPTH 2.7   /* how deep the carving is */
  uniform vec2 size; uniform float dpr, scroll, idle; uniform sampler2D raised;
  uniform vec4 flats[${MAX_FLATS}];   /* centre and half size of text to keep flat */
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
  const make = (type, code) => { const s = gl.createShader(type); gl.shaderSource(s, code); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  const program = gl.createProgram();
  gl.attachShader(program, make(gl.VERTEX_SHADER, vertex)); gl.attachShader(program, make(gl.FRAGMENT_SHADER, fragment));
  gl.linkProgram(program); gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(program, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0);
  const U = Object.fromEntries(['size', 'dpr', 'scroll', 'idle', 'flats'].map(n => [n, gl.getUniformLocation(program, n)]));
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);

  let W, H, dpr, cols, rows, touched, raised, bytes, pointer = null, lastScroll = scrollY, carry = 0;
  function resize() {
    W = innerWidth; H = innerHeight; dpr = Math.min(devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(W*dpr); canvas.height = Math.round(H*dpr); gl.viewport(0, 0, canvas.width, canvas.height);
    cols = Math.ceil(W/CELL); rows = Math.ceil(H/CELL); touched = new Float32Array(cols*rows); raised = new Float32Array(cols*rows); bytes = new Uint8Array(cols*rows);
  }
  function press(x, y, radius = RADIUS, strength = 1) {
    const cx = x/W*cols - .5, cy = y/H*rows - .5, r = radius/CELL, reach = r*2.2;
    for (let j = Math.max(0, Math.floor(cy-reach)); j <= Math.min(rows-1, cy+reach); j++)
      for (let i = Math.max(0, Math.floor(cx-reach)); i <= Math.min(cols-1, cx+reach); i++) {
        const v = strength*Math.exp(-((i-cx)**2 + (j-cy)**2)/(r*r)), k = j*cols+i; if (v > touched[k]) touched[k] = v;
      }
  }
  function touch(x, y) {
    if (still.matches) return;
    const from = pointer || { x, y }, n = Math.max(1, Math.ceil(Math.hypot(x-from.x, y-from.y)/40));
    for (let i = 1; i <= n; i++) press(from.x + (x-from.x)*i/n, from.y + (y-from.y)*i/n);
    pointer = { x, y }; start();
  }

  // Patches that appear by themselves
  let patches = [], recent = [];
  const inside = (r, x, y, gap) => x > r.left-gap && x < r.right+gap && y > r.top-gap && y < r.bottom+gap;
  function covered() { // text, pictures and the bottle, which would hide a patch
    const list = [...flats, ...document.querySelectorAll('.head, main img')].filter(el => !el.closest('.bottle, .hit')).map(el => el.getBoundingClientRect());
    for (const el of document.querySelectorAll('.bottle, .hit img')) { // cut-out bottles: only the glass itself
      const b = el.getBoundingClientRect(); list.push({ left: b.left + b.width*.21, right: b.left + b.width*.63, top: b.top + b.height*.22, bottom: b.top + b.height*.78 });
    }
    return list;
  }
  function findSpot() {
    const open = papers.map(el => el.getBoundingClientRect()).filter(r => Math.min(r.bottom, H) - Math.max(r.top, 0) > 90), hidden = covered();
    if (!open.length) return null;
    for (let i = 0; i < 360; i++) {
      const ease = i < 120 ? 1 : i < 240 ? .55 : .3; // when little paper is free, accept a tighter place
      const r = open[Math.floor(Math.random()*open.length)], top = Math.max(r.top, 0), bottom = Math.min(r.bottom, H);
      const x = W*(.03 + .94*Math.random()), y = top + (bottom-top)*(.05 + .9*Math.random());
      if (hidden.some(h => inside(h, x, y, (W < 700 ? 14 : 44)*ease))) continue;
      if (pointer && Math.hypot(x-pointer.x, y-pointer.y) < 280*ease) continue;
      if (recent.some(s => Math.hypot(x-s.x, y-s.y) < Math.min(W, H)*.36*ease)) continue; // never the same place twice in a row
      return { x, y };
    }
    return null;
  }
  function appear() {
    setTimeout(appear, (EVERY[0] + (EVERY[1]-EVERY[0])*Math.random())*1000);
    if (still.matches || document.hidden || document.querySelector('dialog[open]')) return;
    const spot = findSpot(); if (!spot) return;
    recent = [spot, ...recent].slice(0, 3); const turn = Math.random()*6.283, size = Math.min(PATCH, W*.3); /* smaller on phones */ // two overlapping circles, so its outline is never a plain disc
    patches.push({ x: spot.x, y: spot.y + scrollY, dx: Math.cos(turn)*size*.66, dy: Math.sin(turn)*size*.66, size, age: 0 }); start();
  }
  setTimeout(appear, 900);
  function follow(dy) { // keep raised paper attached to the page while it scrolls
    carry += dy/H*rows; const s = Math.trunc(carry); if (!s) return; carry -= s;
    for (const m of [touched, raised]) {
      if (Math.abs(s) >= rows) m.fill(0);
      else if (s > 0) { m.copyWithin(0, s*cols); m.fill(0, (rows-s)*cols); }
      else { m.copyWithin(-s*cols, 0, (rows+s)*cols); m.fill(0, 0, -s*cols); }
    }
  }

  const boxes = new Float32Array(MAX_FLATS*4); let before = 0, running = false;
  function draw(now) {
    const dt = Math.min(.05, (now-before)/1000 || 0), moved = scrollY-lastScroll; before = now; lastScroll = scrollY; follow(moved);
    if (pointer) press(pointer.x, pointer.y); // stays raised while the pointer rests
    for (const p of patches) {
      p.age += dt; const up = Math.min(1, p.age/1.6), s = .8*up*up*(3-2*up), y = p.y - scrollY;
      press(p.x, y, p.size, s); press(p.x+p.dx, y+p.dy, p.size*.78, s*.9);
    }
    patches = patches.filter(p => p.age < SHOWN);
    const sink = Math.exp(-dt/SINK), rise = 1-Math.exp(-dt/RISE); let change = 0;
    for (let i = 0; i < raised.length; i++) {
      const step = (touched[i]-raised[i])*rise; raised[i] += step; touched[i] *= sink; bytes[i] = raised[i]*255;
      change = Math.max(change, Math.abs(touched[i]-raised[i])*(pointer ? .02 : 1), Math.abs(step));
    }
    if (papers.some(el => { const r = el.getBoundingClientRect(); return r.bottom > 0 && r.top < H; })) {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, cols, rows, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, bytes);
      boxes.fill(0); let k = 0;
      for (const el of flats) { const r = el.getBoundingClientRect(); if (r.bottom < -80 || r.top > H+80 || !r.width || k >= MAX_FLATS) continue; boxes.set([r.left+r.width/2, r.top+r.height/2, r.width/2, r.height/2], 4*k++); }
      // people who ask for less motion get a few faint waves that are always there
      gl.uniform2f(U.size, W, H); gl.uniform1f(U.dpr, dpr); gl.uniform1f(U.scroll, scrollY); gl.uniform1f(U.idle, still.matches ? .4 : 0); gl.uniform4fv(U.flats, boxes);
      gl.drawArrays(gl.TRIANGLES, 0, 3); document.documentElement.classList.add('waves-on');
    }
    if (change > .0015 || moved || patches.length) requestAnimationFrame(draw); else running = false; // nothing left to move, so rest
  }
  function start() { if (!running) { running = true; before = performance.now(); requestAnimationFrame(draw); } }

  addEventListener('pointermove', e => { if (e.pointerType !== 'touch') touch(e.clientX, e.clientY); }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { pointer = null; start(); });
  addEventListener('touchmove', e => { const t = e.touches[0]; if (t) touch(t.clientX, t.clientY); }, { passive: true });
  for (const end of ['touchend', 'touchcancel']) addEventListener(end, () => { pointer = null; start(); }, { passive: true });
  addEventListener('scroll', start, { passive: true }); addEventListener('resize', () => { resize(); start(); }); addEventListener('load', start);
  still.addEventListener('change', () => { pointer = null; patches = []; touched.fill(0); start(); });
  document.fonts?.ready.then(start);
  canvas.addEventListener('webglcontextlost', () => { document.documentElement.classList.remove('waves-on'); document.documentElement.classList.add('no-waves'); });
  resize(); start();
})();
