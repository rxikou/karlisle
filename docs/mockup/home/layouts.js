// Small additions for the layout proposals. The bag, menu and note finder come from home.js.

// A: arrows move the row of perfumes
$$('[data-rail]').forEach(b => b.addEventListener('click', () => { const r = $('.rail'); r.scrollBy({ left: b.dataset.rail * (r.firstElementChild.offsetWidth + 14), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }));

// C: pointing at a name shows its bottle, and the button follows the choice
$$('.c-hero label').forEach(l => {
  const input = l.querySelector('input'), add = $('.c-hero .btn');
  input.addEventListener('change', () => Object.assign(add.dataset, { add: KARLISLE[input.value].n, img: input.value }));
  l.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && !input.checked) { input.checked = true; input.dispatchEvent(new Event('change')); } });
});

// F: "See more" follows the perfume that is showing
const lead = (part, slug) => { const a = part.querySelector('[data-more]'); if (a) { a.href = `perfume-${slug}.html`; a.querySelector('span span').textContent = KARLISLE[slug].n; } };
$$('[name=hero]').forEach(i => i.addEventListener('change', () => lead($('.c-buy'), i.value)));
$$('[data-note]').forEach(b => b.addEventListener('click', () => lead($('.hit'), b.dataset.note)));

// D: the picture follows the perfume being read
if ($('.d')) {
  const pics = $$('.d-pics img'), parts = $$('.d-text section');
  const pick = () => { const line = innerHeight * (innerWidth > 900 ? .5 : .75); let at = 0; parts.forEach((p, i) => { if (p.getBoundingClientRect().top < line) at = i; }); pics.forEach((p, i) => p.classList.toggle('on', i === at)); };
  addEventListener('scroll', pick, { passive: true }); addEventListener('resize', pick); pick();
  addEventListener('load', () => pics.forEach(p => { p.loading = 'eager'; }));
}
