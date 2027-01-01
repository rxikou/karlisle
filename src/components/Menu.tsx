'use client';

import Image from 'next/image';
import { useParams } from 'next/navigation';
import { findPerfume, perfumes } from '@/data/perfumes';
import { bottles } from '@/data/pictures';
import { useStamped } from '@/lib/useScrolled';
import { useUi } from '@/store/uiStore';
import { BOTTLE_SIZES } from './bottleSizes';
import { pages } from './links';
import { Logo } from './Logo';
import { PageLink } from './PageLink';
import { Panel } from './Panel';
import styles from './Menu.module.css';

/** Six names, large, with the bottle beside them. */
export function Menu() {
  const { slug } = useParams<{ slug?: string }>();
  const { shown, pointed, point, closePanel } = useUi();
  const stamped = useStamped();
  const current = pointed ?? (slug && findPerfume(slug)?.slug) ?? shown;

  return (
    <Panel name="menu" className={styles.menu} aria-label="Menu">
      <div className={styles.bar}>
        <button type="button" className={`${styles.close} line`} onClick={() => closePanel('menu')}>
          Close
        </button>
        <span className={styles.logo}>
          <Logo stamped={stamped} />
        </span>
      </div>
      <nav className={styles.names} aria-label="Perfumes">
        <ul>
          {perfumes.map(({ slug, name }) => (
            <li key={slug}>
              <PageLink
                href={`/perfumes/${slug}`}
                data-on={slug === current || undefined}
                onPointerEnter={() => point(slug)}
                onFocus={() => point(slug)}
              >
                {name}
              </PageLink>
            </li>
          ))}
        </ul>
      </nav>
      <div className={styles.bottles} aria-hidden="true">
        {perfumes.map(({ slug }) => (
          <Image key={slug} src={bottles[slug]} alt="" sizes={BOTTLE_SIZES} data-on={slug === current || undefined} />
        ))}
      </div>
      <nav className={styles.more} aria-label="More pages">
        <ul>
          {pages.map(({ href, name }) => (
            <li key={href}>
              <PageLink className="draw" href={href}>
                {name}
              </PageLink>
            </li>
          ))}
        </ul>
      </nav>
    </Panel>
  );
}
