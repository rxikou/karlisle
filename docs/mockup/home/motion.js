// "Waves you can feel": the photos open once, when enough of them can be seen. The other scroll effects need no script.
{
  const parts = $$('#story > *');
  const seen = new IntersectionObserver(list => list.forEach(e => { if (e.isIntersecting) { e.target.classList.replace('wait', 'in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px', threshold: .15 });
  parts.forEach(p => { if (p.getBoundingClientRect().bottom > 0) { p.classList.add('wait'); seen.observe(p); } }); // already scrolled past: leave it as it is
  // pictures are ready before their effect starts
  addEventListener('load', () => $$('main img').forEach(i => { i.loading = 'eager'; i.decode().catch(() => {}); }));
}
