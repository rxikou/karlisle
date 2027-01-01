'use client';

import Image from 'next/image';
import { useState, type CSSProperties } from 'react';
import { BOTTLE_SIZES } from '@/components/bottleSizes';
import { BuyRow } from '@/components/BuyRow';
import { allNotes, getPerfume, perfumes } from '@/data/perfumes';
import { bottles } from '@/data/pictures';
import styles from './Notes.module.css';

/** Choose a note and see the perfume it is in. */
export function Notes() {
  const [chosen, setChosen] = useState('Dalayap zest');
  const [changed, setChanged] = useState(false);
  const { slug } = allNotes.find((note) => note.name === chosen)!;
  const perfume = getPerfume(slug);

  return (
    <section id="notes" className={`${styles.notes} paper`}>
      <div className={styles.pick}>
        <h2 className="flat" data-reveal="words">
          Start with a note you like
        </h2>
        <p className="flat" data-reveal="words">
          Choose one and we’ll show you the perfume it’s in.
        </p>
        <ul className="flat">
          {allNotes.map(({ name, color }, i) => (
            <li key={name} style={{ '--i': i, '--c': color } as CSSProperties}>
              <button
                type="button"
                aria-pressed={name === chosen}
                onClick={() => {
                  setChosen(name);
                  setChanged(true);
                }}
              >
                {name}
              </button>
            </li>
          ))}
        </ul>
      </div>
      <div className={styles.found} aria-live="polite">
        <div className={styles.bottle} data-cutout>
          {perfumes.map((each) => (
            <Image key={each.slug} src={bottles[each.slug]} alt="" sizes={BOTTLE_SIZES} data-on={each.slug === slug || undefined} />
          ))}
        </div>
        <div className={`${styles.words} flat`}>
          <div key={slug} className={changed ? 'arrive' : undefined}>
            <h3>{perfume.name}</h3>
            <p>{perfume.summary}</p>
          </div>
          <BuyRow perfume={perfume} />
        </div>
      </div>
    </section>
  );
}
