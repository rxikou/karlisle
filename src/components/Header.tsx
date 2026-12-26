"use client";

import { useSyncExternalStore } from 'react';
import Link from 'next/link';
import { useUiStore } from '@/store/uiStore';
import { useCartStore } from '@/store/cartStore';

const subscribe = () => () => {};

export default function Header() {
  // The bag lives in the browser, so its count appears only after hydration.
  const mounted = useSyncExternalStore(subscribe, () => true, () => false);
  const openNewsletterModal = useUiStore((state) => state.openNewsletterModal);
  const isMobileMenuOpen = useUiStore((state) => state.isMobileMenuOpen);
  const toggleMobileMenu = useUiStore((state) => state.toggleMobileMenu);
  const closeMobileMenu = useUiStore((state) => state.closeMobileMenu);
  
  const itemCount = useCartStore((state) => state.getItemCount());

  return (
    <>
      <header>
        <button type="button" className="mobile-toggle-btn" onClick={toggleMobileMenu} aria-label="Menu" aria-expanded={isMobileMenuOpen}>
          <span></span>
          <span></span>
          <span></span>
        </button>

        <nav className="primary-nav">
          <ul>
            <li><Link href="/">HOME</Link></li>
            <li>
              <Link href="/catalog">CATALOG</Link>
              <ul className="dropdown">
                <li>
                  <Link href="/catalog">
                    <strong>ALL HOUSES</strong>
                  </Link>
                </li>
                <li>
                  <Link href="/catalog/jean-paul-gaultier">
                    <img src="https://medias.jeanpaulgaultier.com/cdn-cgi/image/width=500,quality=90,format=avif/medias/sys_master/images/hc3/hf6/9925812453406/9925812387870/9925812387870.png" alt="Jean Paul Gaultier" />
                    Jean Paul Gaultier
                  </Link>
                </li>
                <li>
                  <Link href="/catalog/maison-margiela">
                    <img src="https://pinoyfragrance.com/cdn/shop/products/Maison-Martin-Margiela-Jazz-Club-EDT-1_1.jpg?v=1667741706" alt="Maison Margiela" />
                    Maison Margiela
                  </Link>
                </li>
                <li>
                  <Link href="/catalog/maison-francis-kurkdjian">
                    <img src="https://www.franciskurkdjian.com/dw/image/v2/BJSB_PRD/on/demandware.static/-/Sites-mfk-master-catalog/default/dwf62a7f6b/Packshots%202022/Rouge%20540/PACKSHOT_ROUGE_540_70ML_EXT_VUE1-FACE_FOND-TRANSPARENT_460x460.png?sw=640&sh=640&strip=false" alt="Maison Francis Kurkdjian" />
                    Maison Francis Kurkdjian
                  </Link>
                </li>
              </ul>
            </li>
          </ul>
        </nav>

        <div className="logo-container">
          <Link href="/"><h2>FRANÇOIS GRÉGOIRE</h2></Link>
        </div>

        <nav className="secondary-nav">
          <ul>
            <li>
              <a 
                href="#" 
                id="mailIcon" 
                onClick={(e) => { e.preventDefault(); openNewsletterModal(); }}
                title="VIP Newsletter"
              >
                <img src="/assets/images/mail-icon2.png" alt="VIP Newsletter" />
              </a>
            </li>
            <li className="cart-nav-item">
              <Link href="/cart" title="Shopping Bag">
                <img src="/assets/images/cart-icon.png" alt="Shopping Bag" />
                {mounted && itemCount > 0 && (
                  <span className="cart-badge">{itemCount}</span>
                )}
              </Link>
            </li>
          </ul>
        </nav>
      </header>

      {/* Mobile Drawer Menu */}
      {isMobileMenuOpen && (
        <div className="mobile-menu-overlay" onClick={closeMobileMenu}>
          <div className="mobile-menu-drawer" onClick={(e) => e.stopPropagation()}>
            <div className="mobile-menu-header">
              <h3>FRANÇOIS GRÉGOIRE</h3>
              <button type="button" className="mobile-close-btn" onClick={closeMobileMenu} aria-label="Close menu">&times;</button>
            </div>
            <ul className="mobile-nav-list">
              <li><Link href="/" onClick={closeMobileMenu}>HOME</Link></li>
              <li><Link href="/catalog" onClick={closeMobileMenu}>FULL CATALOG</Link></li>
              <li className="mobile-divider">THE HOUSES</li>
              <li><Link href="/catalog/jean-paul-gaultier" onClick={closeMobileMenu}>Jean Paul Gaultier</Link></li>
              <li><Link href="/catalog/maison-margiela" onClick={closeMobileMenu}>Maison Margiela</Link></li>
              <li><Link href="/catalog/maison-francis-kurkdjian" onClick={closeMobileMenu}>Maison Francis Kurkdjian</Link></li>
              <li className="mobile-divider">MY ORDER</li>
              <li><Link href="/cart" onClick={closeMobileMenu}>Shopping Bag {mounted && itemCount > 0 ? `(${itemCount})` : ''}</Link></li>
            </ul>
          </div>
        </div>
      )}
    </>
  );
}
