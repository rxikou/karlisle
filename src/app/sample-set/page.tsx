import type { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import type { CSSProperties } from 'react';
import { AddButton } from '@/components/AddButton';
import { perfumes } from '@/data/perfumes';
import { getProduct } from '@/data/products';
import box from '@/images/buying/box.webp';
import shareBox from '@/images/share/sample-set.jpg';
import { formatPrice } from '@/lib/money';
import { share } from '@/lib/share';
import styles from './page.module.css';

export const metadata: Metadata = {
  title: 'Sample set',
  description: 'One 2 ml vial of each Karlisle perfume, in one box.',
  openGraph: share('Sample set', shareBox, 'An open box with six small vials'),
};

export default function SampleSetPage() {
  return (
    <section className={`${styles.set} paper`}>
      <div className={`${styles.say} flat`}>
        <h1>Try all six</h1>
        <p>One 2 ml vial of each perfume, to wear at home before you choose a bottle.</p>
      </div>
      <Image
        className={styles.box}
        src={box}
        alt="An open white box with six vials, one of each perfume, and the Karlisle logo inside the lid"
        sizes="(max-width: 900px) 108vw, 66vw"
        preload
      />
      <ul className={`${styles.names} flat`}>
        {perfumes.map(({ slug, name, summary, notes }, i) => (
          <li key={slug} data-reveal="words" style={{ '--i': i } as CSSProperties}>
            <Link href={`/perfumes/${slug}`} style={{ '--c': notes.find((note) => summary.startsWith(note.name))!.color } as CSSProperties}>
              <b>{name}</b>
              <span>{summary}</span>
            </Link>
          </li>
        ))}
      </ul>
      <div className={`${styles.price} buy flat`}>
        <span>{formatPrice(getProduct('sample-set').price)}</span>
        <AddButton id="sample-set" />
      </div>
    </section>
  );
}
