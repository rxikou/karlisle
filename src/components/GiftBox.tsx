'use client';

import { useId, useRef } from 'react';
import { GIFT_PRICE } from '@/data/products';
import { MAX_MESSAGE } from '@/lib/limits';
import { formatPrice } from '@/lib/money';
import { useBag } from '@/store/bagStore';
import { GiftCard } from './GiftCard';
import styles from './Gift.module.css';

/** The gift switch, the message and a picture of the card. Used in the bag and at checkout. */
export function GiftBox({ className = '', sizes }: { className?: string; sizes: string }) {
  const { gift, message, setGift, setMessage } = useBag();
  const box = useRef<HTMLDivElement>(null);
  const id = useId();
  const left = MAX_MESSAGE - message.length;

  return (
    <div ref={box} className={`${styles.box} ${className}`} data-on={gift || undefined}>
      <label className={styles.switch}>
        <input type="checkbox" role="switch" checked={gift} onChange={(event) => setGift(event.target.checked)} />
        <span>Make it a gift</span>
        <span>{formatPrice(GIFT_PRICE)}</span>
      </label>
      <div
        className={styles.more}
        inert={!gift}
        onTransitionEnd={(event) => {
          if (gift && event.propertyName === 'grid-template-rows') box.current!.scrollIntoView({ block: 'nearest' });
        }}
      >
        <div>
          <div className={styles.inside}>
            <GiftCard message={message} hint="Your message" sizes={sizes} />
            <div className={styles.write}>
              <label htmlFor={id}>Message on the card</label>
              <textarea
                id={id}
                rows={3}
                maxLength={MAX_MESSAGE}
                value={message}
                aria-describedby={`${id}-left`}
                onChange={(event) => setMessage(event.target.value)}
              />
              <p id={`${id}-left`}>
                {message
                  ? `${left} ${left === 1 ? 'character' : 'characters'} left`
                  : `Up to ${MAX_MESSAGE} characters. Leave it empty for a blank card.`}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
