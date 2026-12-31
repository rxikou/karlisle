'use client';

import { usePathname } from 'next/navigation';
import { useEffect, useState } from 'react';
import { BANNER_KEY } from './bannerScript';
import styles from './Banner.module.css';

export function Banner() {
  const [folded, setFolded] = useState(false);
  const pathname = usePathname();

  // The next page can use the free space at once. This page keeps its height, so nothing jumps while the banner folds
  useEffect(
    () => () => {
      if (folded) document.documentElement.dataset.banner = 'closed';
    },
    [folded, pathname]
  );

  function fold() {
    setFolded(true);
    document.querySelector<HTMLElement>('[data-logo]')?.focus({ preventScroll: true });
    try {
      sessionStorage.setItem(BANNER_KEY, 'closed');
    } catch {}
  }

  return (
    <aside className={`${styles.banner} flat`} data-folded={folded || undefined} aria-label="Shop message">
      <p>Free delivery in the Philippines</p>
      <button type="button" className={styles.close} aria-label="Close this message" onClick={fold}>
        ×
      </button>
    </aside>
  );
}
