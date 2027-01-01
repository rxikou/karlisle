import Image from 'next/image';
import { perfumes } from '@/data/perfumes';
import { GIFT_PRICE } from '@/data/products';
import logo from '@/images/karlisle-white.svg';
import { formatPrice } from '@/lib/money';
import { pages } from './links';
import { PageLink } from './PageLink';
import styles from './Footer.module.css';

const ABOUT = 'Karlisle is a concept perfume brand. Orders here are a demo, and nothing is charged.';

/** One line, for checkout. */
export const QuietFooter = () => <footer className={styles.quiet}>{ABOUT}</footer>;

/** A band of the carved cap, then black. It lies under the page, and the page uncovers it. */
export function Footer() {
  return (
    <footer className={styles.footer}>
      <div className={styles.band} />
      <div className={styles.columns}>
        <div className={styles.logo}>
          <Image src={logo} alt="Karlisle" />
        </div>
        <nav className={styles.perfumes} aria-label="All perfumes">
          <h2>Perfumes</h2>
          <ul>
            {perfumes.map(({ slug, name }) => (
              <li key={slug}>
                <PageLink className="draw" href={`/perfumes/${slug}`}>
                  {name}
                </PageLink>
              </li>
            ))}
          </ul>
        </nav>
        <nav className={styles.explore} aria-label="Explore">
          <h2>Explore</h2>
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
        <div className={styles.know}>
          <h2>Good to know</h2>
          <p>Free delivery in the Philippines. Any order can be a gift for {formatPrice(GIFT_PRICE)}.</p>
        </div>
      </div>
      <div className={styles.end}>
        <p>{ABOUT}</p>
        <p>
          Want a shop like this?{' '}
          <a className="line" href="mailto:tech.seanekarl@gmail.com">
            tech.seanekarl@gmail.com
          </a>{' '}
          or{' '}
          <a className="line" href="https://www.linkedin.com/in/seane-garcia/">
            LinkedIn
          </a>
        </p>
      </div>
    </footer>
  );
}
