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

// Choosing a perfume swaps the bottle
$$('[name=hero]').forEach(input => input.addEventListener('change', () => {
  const p = KARLISLE[input.value];
  $$('.bottle img').forEach(img => { const on = img.dataset.b === input.value; img.classList.toggle('on', on); img.alt = on ? p.n + ' bottle' : ''; });
  $('.now b').textContent = p.n; $('.now p').textContent = p.l;
}));
// Load the other bottles once the page is ready, so switching is instant
addEventListener('load', () => $$('.bottle img').forEach(img => { img.loading = 'eager'; }));

$$('[data-note]').forEach(b => b.addEventListener('click', () => {
  $$('[data-note]').forEach(o => o.setAttribute('aria-pressed', o === b));
  const p = KARLISLE[b.dataset.note], hit = $('.hit'), add = hit.querySelector('button');
  hit.querySelector('img').src = `images/${b.dataset.note}-s.webp`; hit.querySelector('h3').textContent = p.n; hit.querySelector('p').textContent = p.d;
  Object.assign(add.dataset, { add: p.n, img: b.dataset.note });
}));

// A small working bag. It is kept while this browser tab is open, so it follows you between pages
const KEEP = 'karlisle-bag', sheet = $('.bag'), gift = sheet.querySelector('[data-gift]');
let saved = {}; try { saved = JSON.parse(sessionStorage.getItem(KEEP)) || {}; } catch {}
const bag = new Map((saved.items || []).map(i => [i.name, i])); if (gift) gift.checked = !!saved.gift;
function show() {
  const items = [...bag.values()], count = items.reduce((n, i) => n + i.q, 0);
  $('[data-count]').textContent = `(${count})`;
  sheet.querySelector('ul').replaceChildren(...items.map(i => {
    const li = document.createElement('li');
    li.innerHTML = `<img src="images/${i.img}${i.img === 'vials' ? '' : '-sun'}.webp" alt=""><div><b></b><div class="qty"><button data-step="-1">−</button><span>${i.q}</span><button data-step="1">+</button></div></div><span>${peso(i.q * i.price)}</span>`;
    li.querySelector('b').textContent = i.name;
    li.querySelectorAll('[data-step]').forEach(b => { b.setAttribute('aria-label', (b.dataset.step > 0 ? 'Add one ' : 'Remove one ') + i.name); b.addEventListener('click', () => {
      i.q += +b.dataset.step; if (i.q < 1) bag.delete(i.name); show();
      (sheet.querySelector(`[aria-label="${b.getAttribute('aria-label')}"]`) || sheet.querySelector('[data-close]')).focus();
    }); });
    return li;
  }));
  sheet.querySelector('.none').hidden = count > 0; sheet.querySelector('.tot').hidden = !count; if (gift) gift.closest('label').hidden = !count;
  sheet.querySelector('.tot b').textContent = peso(items.reduce((n, i) => n + i.q * i.price, gift?.checked ? 250 : 0));
  try { sessionStorage.setItem(KEEP, JSON.stringify({ items, gift: !!gift?.checked })); } catch {}
}
gift?.addEventListener('change', show);
$$('[data-add]').forEach(b => b.addEventListener('click', () => {
  const { add: name, price, img } = b.dataset, i = bag.get(name) || { name, price: +price, img, q: 0 };
  i.q++; bag.set(name, i); show(); $('[role=status]').textContent = `${name} added to bag`; sheet.showModal();
  // The button says "Added" for a moment and keeps its width
  b.style.minWidth = b.getBoundingClientRect().width + 'px'; b.dataset.says ||= b.textContent; b.textContent = 'Added'; b.classList.add('on');
  clearTimeout(b.wait); b.wait = setTimeout(() => { b.textContent = b.dataset.says; b.classList.remove('on'); }, 1500);
}));
$('.bagb').addEventListener('click', () => sheet.showModal());
$('.menub').addEventListener('click', () => ($('.menu-all') || $('.menu')).showModal());
// The large menu: the bottle follows the name, and its logo starts exactly where the header's logo is
const all = $('.menu-all');
if (all) {
  const see = k => all.querySelectorAll('[data-p]').forEach(e => e.classList.toggle('on', e.dataset.p === k));
  const ready = () => all.querySelectorAll('img').forEach(i => { i.loading = 'eager'; });
  $('.menub').addEventListener('pointerenter', ready, { once: true });
  $('.menub').addEventListener('click', () => {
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
$$('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-close], .menu a')) d.close(); }));
show();
