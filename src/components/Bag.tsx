'use client';

import Image from 'next/image';
import { useRef } from 'react';
import { bagPictures } from '@/data/pictures';
import { GIFT_PRICE, getProduct, type ProductId } from '@/data/products';
import { MAX_QUANTITY } from '@/lib/limits';
import { formatPrice } from '@/lib/money';
import { bagTotal, useBag } from '@/store/bagStore';
import { useUi } from '@/store/uiStore';
import { Panel } from './Panel';
import styles from './Bag.module.css';

export function Bag() {
  const { lines, gift, setQuantity, setGift } = useBag();
  const closePanel = useUi((state) => state.closePanel);
  const close = useRef<HTMLButtonElement>(null);

  function change(id: ProductId, quantity: number) {
    setQuantity(id, quantity);
    if (quantity < 1) close.current?.focus(); // the button that was pressed is gone
  }

  return (
    <Panel name="bag" className={styles.bag} aria-labelledby="bag-title">
      <div className={styles.top}>
        <h2 id="bag-title">Your bag</h2>
        <button type="button" ref={close} className="line" onClick={() => closePanel('bag')}>
          Close
        </button>
      </div>
      {lines.length === 0 ? (
        <p>Your bag is empty.</p>
      ) : (
        <>
          <ul className={styles.lines}>
            {lines.map(({ id, quantity }) => {
              const { name, price } = getProduct(id);
              return (
                <li key={id}>
                  <Image src={bagPictures[id]} alt="" sizes="110px" />
                  <div>
                    <b>{name}</b>
                    <div className={styles.amount}>
                      <button type="button" className="step" aria-label={`Remove one ${name}`} onClick={() => change(id, quantity - 1)}>
                        −
                      </button>
                      <span>{quantity}</span>
                      <button
                        type="button"
                        className="step"
                        aria-label={`Add one ${name}`}
                        disabled={quantity >= MAX_QUANTITY}
                        onClick={() => change(id, quantity + 1)}
                      >
                        +
                      </button>
                    </div>
                    {quantity >= MAX_QUANTITY && <p className={styles.most}>{MAX_QUANTITY} is the most per order</p>}
                  </div>
                  <span>{formatPrice(price * quantity)}</span>
                </li>
              );
            })}
          </ul>
          <label className={styles.gift}>
            <input type="checkbox" checked={gift} onChange={(event) => setGift(event.target.checked)} />
            <span>Make it a gift</span>
            <span>{formatPrice(GIFT_PRICE)}</span>
          </label>
          <div className={styles.total}>
            <span>Total</span>
            <b>{formatPrice(bagTotal(lines, gift))}</b>
          </div>
          <p className={styles.soon}>Checkout is not open yet. Your bag stays here until it is.</p>
        </>
      )}
    </Panel>
  );
}
