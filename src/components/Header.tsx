'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useRef } from 'react';
import { useScrolled, useStamped } from '@/lib/useScrolled';
import { countItems, useBag } from '@/store/bagStore';
import { useUi } from '@/store/uiStore';
import { Logo } from './Logo';
import { useAtCheckout } from './ShopOnly';
import styles from './Header.module.css';

export function Header() {
  const header = useRef<HTMLElement>(null);
  const scrolled = useScrolled();
  const stamped = useStamped();
  const count = useBag((state) => countItems(state.lines));
  const openPanel = useUi((state) => state.openPanel);
  const home = usePathname() === '/';
  const checkout = useAtCheckout();

  function openMenu() {
    // The menu's logo has to sit exactly on this one, also while the banner is still there
    const top = Math.max(0, header.current!.getBoundingClientRect().top);
    document.documentElement.style.setProperty('--menu-top', `${top}px`);
    openPanel('menu');
  }

  return (
    <header ref={header} className={styles.header} data-scrolled={scrolled || undefined}>
      {checkout ? (
        <button type="button" className={`${styles.word} draw`} aria-haspopup="dialog" onClick={() => openPanel('bag')}>
          Back to bag
        </button>
      ) : (
        <button type="button" className={`${styles.word} draw`} aria-haspopup="dialog" onClick={openMenu}>
          Menu
        </button>
      )}
      <Link
        className={styles.logo}
        href="/"
        aria-label="Karlisle home"
        data-logo
        onClick={(event) => {
          if (!home || event.metaKey || event.ctrlKey) return;
          event.preventDefault();
          scrollTo({ top: 0 });
        }}
      >
        <Logo stamped={stamped} />
      </Link>
      {!checkout && (
        <button type="button" className={`${styles.word} draw`} aria-haspopup="dialog" onClick={() => openPanel('bag')}>
          Bag <span>({count})</span>
        </button>
      )}
    </header>
  );
}
