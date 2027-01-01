import Image from 'next/image';
import Link from 'next/link';
import type { CSSProperties } from 'react';
import { AddButton } from '@/components/AddButton';
import { getProduct } from '@/data/products';
import vials from '@/images/home/vials.webp';
import { formatPrice } from '@/lib/money';
import styles from './SampleSet.module.css';

/* The photo with empty vials is laid over the full one in strips, one strip per vial and one for the paper after it,
   so each vial can fill at its own time. Measured in the photo, which is 1530 pixels wide. */
const PHOTO = 1530;
const FIRST = 148;
const STEP = 216;
const GLASS = 121;

const strip = (i: number, from: number, to: number): CSSProperties => {
  const width = to - from;
  return {
    '--i': i,
    left: `${(from / PHOTO) * 100}%`,
    width: `${(width / PHOTO) * 100}%`,
    backgroundSize: `${(PHOTO / width) * 100}% 100%`,
    backgroundPosition: `${(from / (PHOTO - width)) * 100}% 0`,
  } as CSSProperties;
};

const strips = Array.from({ length: 6 }, (_, i) => {
  const glass = FIRST + STEP * i;
  const after = glass + GLASS;
  return { glass: strip(i, glass, after), paper: strip(i, after, i < 5 ? glass + STEP : PHOTO) };
});

/** The six sample vials. They fill while you scroll. */
export function SampleSet() {
  return (
    <section id="set" className={`${styles.set} section paper`}>
      <h2 className="flat" data-reveal="words">
        Try all six first
      </h2>
      <div className={styles.vials}>
        {/* Not resized, so it matches the photo of the empty vials exactly */}
        <Image src={vials} alt="Six small sample vials lying on waved paper" unoptimized />
        <div className={styles.pour} aria-hidden="true">
          <i className={styles.paper} style={strip(0, 0, FIRST)} />
          {strips.map(({ glass, paper }, i) => [
            <i key={`glass-${i}`} style={glass} />,
            <i key={`paper-${i}`} className={styles.paper} style={paper} />,
          ])}
        </div>
      </div>
      <div className={`${styles.words} flat`} data-reveal="words">
        <p>Six 2 ml vials, one of each perfume. Wear them for a week before you choose a bottle.</p>
        <div className="buy">
          <span>{formatPrice(getProduct('sample-set').price)}</span>
          <div className="two">
            <AddButton id="sample-set" />
            <Link className="line" href="/sample-set">
              See more<span className="sr"> about the sample set</span>
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}
