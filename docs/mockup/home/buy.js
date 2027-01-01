// Written by design/buypages.py
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const peso = n => '₱' + n.toLocaleString('en-PH');

// The header turns white as soon as the page moves under it
const head = $('.head');
const tint = () => {
  head.classList.toggle('solid', scrollY > 24);
  // Further down, the logo closes into its stamp. The gap between the two points stops it flickering
  if (scrollY > 150) head.classList.add('few'); else if (scrollY < 70) head.classList.remove('few');
};
addEventListener('scroll', tint, { passive: true }); tint();

// ---------- Bag, sample set, gift, checkout and order (mockup) ----------
const KEEP = 'karlisle-bag', DONE = 'karlisle-order', NAMES = Object.keys(KARLISLE), GIFT = 250, MOST = 10, LETTERS = 120;
const sheet = $('.bag'), say = t => { $('[role=status]').textContent = t; }, page = location.pathname.split('/').pop();
const read = k => { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } }, write = (k, v) => { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch {} };
const DEMO = { items: [{ name: 'Dalayap', price: 5900, img: 'dalayap', q: 1 }, { name: 'Sample set', price: 1450, img: 'vials', q: 1 }], gift: true, msg: 'Happy birthday, Lola. This one smells like your garden after the rain.' };
let state = read(KEEP) || { items: [] };
if (page === 'checkout.html' && !state.items?.length) state = DEMO; // only here so this mockup can be opened by itself
state = { items: state.items || [], gift: !!state.gift, msg: state.msg || '' };
if (page === 'order.html') { state = read(DONE) || { ...DEMO, no: 'K-1042' }; }

const SET = i => i.img === 'vials', sum = s => s.items.reduce((n, i) => n + i.q * i.price, s.gift && s.items.length ? GIFT : 0);
const thumb = i => { const d = document.createElement('div'); d.className = 'th'; d.innerHTML = `<img src="images/${SET(i) ? 'sampler-s' : i.img + '-sun'}.webp" alt="">`; return d; };

// The gift: a switch, the message and a picture of the card. The bag and the checkout page share it
const card = '<figure class="card"><img src="images/gift.webp" alt="A box wrapped in waved paper with black ribbon, and a card" width="1400" height="980"><p data-msg></p></figure>';
$$('[data-giftbox]').forEach((box, n) => {
  box.innerHTML = `<label class="gift"><input type="checkbox" data-gift><span>Make it a gift</span><span>₱250</span></label><div class="more"><div><div class="in">${card}<div class="wr"><label for="msg${n}">Message on the card</label><textarea id="msg${n}" maxlength="${LETTERS}" rows="3" aria-describedby="left${n}"></textarea><p class="small" id="left${n}" data-left></p></div></div></div></div>`;
  box.querySelector('[data-gift]').addEventListener('change', e => { state.gift = e.target.checked; show(); if (state.gift) setTimeout(() => box.scrollIntoView({ block: 'nearest', behavior: 'smooth' }), 420); });
  box.querySelector('textarea').addEventListener('input', e => { state.msg = e.target.value.replace(/\s*\n\s*/g, ' '); show(e.target); });
});
// The message starts large and gets smaller until it fits on the card
const fit = p => { let s = 5.6; do p.style.fontSize = (s -= .2) + 'cqw'; while (s > 2.8 && p.scrollHeight > p.clientHeight + 1); };
function cards() { $$('[data-msg]').forEach(p => { p.innerHTML = '<span></span>'; p.firstChild.textContent = state.msg || (page === 'order.html' ? '' : 'Your message'); p.classList.toggle('empty', !state.msg); if (p.clientWidth) fit(p); }); }

const line = i => { const li = document.createElement('li'), d = document.createElement('div'); li.append(thumb(i), d); d.innerHTML = '<b></b>'; d.firstChild.textContent = i.name; if (SET(i)) d.insertAdjacentHTML('beforeend', '<p class="small">One of each, 2 ml</p>'); return li; };
function show(from) {
  const { items, gift } = state, count = items.reduce((n, i) => n + i.q, 0), total = peso(sum(state));
  $$('[data-count]').forEach(e => { e.textContent = `(${page === 'order.html' ? 0 : count})`; }); $$('[data-total]').forEach(e => { e.textContent = total; });
  $$('[data-lines]').forEach(ul => ul.replaceChildren(...items.map(i => {
    const li = line(i), d = li.lastChild, what = i.name; d.insertAdjacentHTML('beforeend', `<div class="qty"><button type="button" data-step="-1">−</button><span>${i.q}</span><button type="button" data-step="1"${i.q >= MOST ? ' disabled' : ''}>+</button></div>`);
    li.insertAdjacentHTML('beforeend', `<span>${peso(i.q * i.price)}</span>`);
    li.querySelectorAll('[data-step]').forEach(b => { b.setAttribute('aria-label', (b.dataset.step > 0 ? 'Add one ' : 'Remove one ') + what); b.addEventListener('click', () => { i.q += +b.dataset.step; if (i.q < 1) state.items = items.filter(x => x !== i); show(); ([...sheet.querySelectorAll('[data-step]')].find(x => x.getAttribute('aria-label') === b.getAttribute('aria-label') && !x.disabled) || sheet.querySelector('[data-close]')).focus(); }); });
    return li;
  })));
  $$('[data-sum]').forEach(ul => ul.replaceChildren(...items.map(i => { const li = line(i); if (i.q > 1) li.querySelector('b').append(` × ${i.q}`); li.insertAdjacentHTML('beforeend', `<span>${peso(i.q * i.price)}</span>`); return li; })));
  $$('[data-giftrow]').forEach(e => { e.hidden = !gift; });
  if (sheet) { sheet.classList.toggle('is-empty', !count || page === 'order.html'); }
  $$('[data-giftbox]').forEach(b => { b.classList.toggle('on', gift); b.querySelector('[data-gift]').checked = gift; b.querySelector('.more').inert = !gift; const t = b.querySelector('textarea'); if (t !== from) t.value = state.msg; const n = LETTERS - state.msg.length; b.querySelector('[data-left]').textContent = state.msg ? `${n} ${n === 1 ? 'character' : 'characters'} left` : `Up to ${LETTERS} characters. Leave it empty for a blank card.`; });
  cards(); if (page !== 'order.html') write(KEEP, state);
}
const openBag = () => { sheet.showModal(); cards(); };
$('.bagb').addEventListener('click', () => requestAnimationFrame(cards)); addEventListener('resize', cards); document.fonts?.ready.then(cards);

// ---------- Sample set ----------
$('[data-addset]')?.addEventListener('click', () => { const had = state.items.find(SET); if (had) had.q = Math.min(MOST, had.q + 1); else state.items.push({ name: 'Sample set', price: 1450, img: 'vials', q: 1 }); show(); say('Sample set added to bag'); openBag(); });

// ---------- Checkout ----------
const form = $('.k-form');
if (form) {
  const SAMPLE = { email: 'maria@example.com', name: 'Maria Santos', address: '12 Sampaguita Street, San Roque', city: 'Marikina', postal: '1801' };
  const WHY = { email: v => !v ? 'Enter your email.' : /^\S+@\S+\.\S+$/.test(v) ? '' : 'This email looks incomplete. It should be like name@example.com.', name: v => v ? '' : 'Enter your name.', address: v => v ? '' : 'Enter your address.', city: v => v ? '' : 'Enter your city.', postal: v => /^\d{4}$/.test(v) ? '' : 'Enter the four numbers of your postal code.' };
  const check = i => { const why = WHY[i.name](i.value.trim()), e = $(`#${i.name}-e`); e.textContent = why; e.hidden = !why; i.setAttribute('aria-invalid', !!why); why ? i.setAttribute('aria-describedby', e.id) : i.removeAttribute('aria-describedby'); return !why; };
  const fields = Object.keys(WHY).map(n => form.elements[n]);
  fields.forEach(i => { i.addEventListener('blur', () => i.value && check(i)); i.addEventListener('input', () => i.getAttribute('aria-invalid') === 'true' && check(i)); });
  $('[data-sample]').addEventListener('click', () => { fields.forEach(i => { i.value = SAMPLE[i.name]; check(i); }); say('Sample details filled in'); });
  if (innerWidth < 901) $('.k-sum details').open = false;
  form.addEventListener('submit', e => {
    e.preventDefault(); const no = $('[data-declined]'), bad = fields.filter(i => !check(i)); no.hidden = true; if (bad.length) return bad[0].focus();
    const b = e.submitter || form.querySelector('.btn'), all = form.querySelectorAll('.pay button'); all.forEach(x => { x.disabled = true; }); const pay = form.querySelector('.pay .btn'), was = pay.innerHTML; pay.style.minWidth = pay.offsetWidth + 'px'; pay.textContent = 'One moment'; pay.classList.add('on');
    setTimeout(() => { if (b.value === 'decline') { all.forEach(x => { x.disabled = false; }); pay.innerHTML = was; pay.classList.remove('on'); show(); no.hidden = false; pay.focus(); return; } write(DONE, { ...state, no: 'K-' + (1000 + Math.floor(Math.random() * 9000)) }); write(KEEP, { items: [] }); location.href = 'order.html'; }, 900);
  });
}
// ---------- Order ----------
if (page === 'order.html') { $('[data-no]').textContent = state.no; $('[data-pic]').innerHTML = state.gift ? card : ''; if (!state.gift) { const i = state.items[0]; $('[data-pic]').append(Object.assign(new Image(), SET(i) ? { src: 'images/sampler.webp', alt: 'The sample set in its box', className: 'boxpic' } : { src: `images/${i.img}-sun.webp`, alt: `${i.name} bottle` })); } show(); }
$('.bagb').addEventListener('click', () => sheet.showModal());
$('.menub')?.addEventListener('click', () => ($('.menu-all') || $('.menu')).showModal());
// The large menu: the bottle follows the name, and its logo starts exactly where the header's logo is
const all = $('.menu-all');
if (all) {
  const see = k => all.querySelectorAll('[data-p]').forEach(e => e.classList.toggle('on', e.dataset.p === k));
  const ready = () => all.querySelectorAll('img').forEach(i => { i.loading = 'eager'; });
  $('.menub')?.addEventListener('pointerenter', ready, { once: true });
  $('.menub')?.addEventListener('click', () => {
    ready(); see($('[name=hero]:checked')?.value || all.dataset.now);
    all.style.setProperty('--at', Math.max(0, head.getBoundingClientRect().top) + 'px');
    all.classList.toggle('few', head.classList.contains('few'));
  }, true);
  all.querySelectorAll('.names a').forEach(a => ['pointerenter', 'focus'].forEach(v => a.addEventListener(v, () => see(a.dataset.p))));
  // Links to a part of this page close the menu; it is also closed when you come back with the browser's back button
  all.addEventListener('click', e => { const a = e.target.closest('a'); if (a?.hash && a.pathname === location.pathname) all.close(); });
  addEventListener('pageshow', e => e.persisted && all.close());
}
// Closing the banner folds it away and is remembered while this tab is open
$('.ban .x')?.addEventListener('click', () => {
  $('.ban').classList.add('off'); $('.logo').focus({ preventScroll: true });
  try { sessionStorage.setItem('karlisle-ban', '1'); } catch {}
});
$$('dialog').forEach(d => d.addEventListener('click', e => { if ((e.target === d && e.clientX < d.offsetLeft) || e.target.closest('[data-close], .menu a')) d.close(); }));
show();
