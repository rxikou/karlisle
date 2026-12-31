'use client';

import Image from 'next/image';
import { useState } from 'react';
import { BOTTLE_SIZES } from '@/components/bottleSizes';
import { BuyRow } from '@/components/BuyRow';
import { getPerfume, perfumes, type Slug } from '@/data/perfumes';
import { bottles } from '@/data/pictures';
import { useUi } from '@/store/uiStore';
import styles from './Hero.module.css';

/** First screen: point at a name, or choose it, to see its bottle. */
export function Hero() {
  const { shown, show } = useUi();
  const [changed, setChanged] = useState(false);
  const perfume = getPerfume(shown);

  function choose(slug: Slug) {
    if (slug === shown) return;
    setChanged(true);
    show(slug);
  }

  return (
    <section className={`${styles.hero} paper`}>
      <h1 className="flat">Six perfumes, one simple bottle</h1>
      <fieldset>
        <legend className="sr">Choose a perfume to see</legend>
        {perfumes.map(({ slug, name }) => (
          <label
            key={slug}
            className="flat"
            onPointerEnter={(event) => {
              if (event.pointerType === 'mouse') choose(slug);
            }}
          >
            <input type="radio" name="perfume" value={slug} checked={slug === shown} onChange={() => choose(slug)} />
            <span>{name}</span>
          </label>
        ))}
      </fieldset>
      <div className={styles.bottle} data-cutout>
        {perfumes.map(({ slug, name }) => (
          <Image
            key={slug}
            src={bottles[slug]}
            alt={slug === shown ? `${name} bottle` : ''}
            sizes={BOTTLE_SIZES}
            data-on={slug === shown || undefined}
            loading={slug === 'ylang-sunrise' ? 'eager' : 'lazy'}
            fetchPriority={slug === 'ylang-sunrise' ? 'high' : 'low'}
          />
        ))}
      </div>
      <div className={`${styles.words} flat`}>
        <div aria-live="polite">
          <b className="sr">{perfume.name}</b>
          <p key={shown} className={changed ? 'arrive' : undefined}>
            {perfume.story}
          </p>
        </div>
        <BuyRow perfume={perfume} />
      </div>
    </section>
  );
}
