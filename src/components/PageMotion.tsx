'use client';

import { usePathname } from 'next/navigation';
import { useEffect, useLayoutEffect, useRef } from 'react';

/** A new page fades in, and the parts marked data-reveal arrive once, when enough of them can be seen:
 *  "photo" opens from a wave-shaped edge, "words" rise a little. The styles are at the end of globals.css. */
export function PageMotion() {
  const pathname = usePathname();
  const shown = useRef(pathname);
  const back = useRef(false);

  useEffect(() => {
    const note = () => {
      back.current = location.pathname !== shown.current; // not between two parts of one page
    };
    addEventListener('popstate', note);
    return () => removeEventListener('popstate', note);
  }, []);

  useLayoutEffect(() => {
    const main = document.querySelector('main')!;
    const arriving = shown.current !== pathname;
    const returning = back.current;
    shown.current = pathname;
    back.current = false;

    // The keyboard continues from the new page, not from the link in the old one
    if (arriving && !returning) main.focus({ preventScroll: true });
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (arriving) main.animate({ opacity: [0, 1] }, { duration: 320, easing: 'ease' });
    if (returning) return; // going back shows the page the way it was left

    const seen = new IntersectionObserver(
      (entries) => {
        for (const { isIntersecting, target, boundingClientRect } of entries) {
          if (!isIntersecting) continue;
          // A row arrives together, with what is still outside at its side. Otherwise nobody sees there is more to swipe to
          for (const part of target.parentElement!.children) {
            if (part !== target && part.getBoundingClientRect().top !== boundingClientRect.top) continue;
            if (!(part instanceof HTMLElement) || part.dataset.seen !== 'wait') continue;
            part.dataset.seen = 'in';
            seen.unobserve(part);
          }
        }
      },
      { rootMargin: '0px 0px -12% 0px', threshold: 0.15 }
    );
    for (const part of main.querySelectorAll<HTMLElement>('[data-reveal]')) {
      if (!arriving && part.getBoundingClientRect().top < innerHeight) continue; // already on screen: hiding it now would blink
      part.dataset.seen = 'wait';
      seen.observe(part);
    }
    return () => seen.disconnect();
  }, [pathname]);

  return null;
}
