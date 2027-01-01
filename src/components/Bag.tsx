'use client';

import Image from 'next/image';
import Link from 'next/link';
import { useRef } from 'react';
import { bagPictures } from '@/data/pictures';
import { getProduct, type ProductId } from '@/data/products';
import { MAX_QUANTITY } from '@/lib/limits';
import { formatPrice } from '@/lib/money';
import { bagTotal, useBag } from '@/store/bagStore';
import { useUi } from '@/store/uiStore';
import { GiftBox } from './GiftBox';
import { Panel } from './Panel';
import styles from './Bag.module.css';

export function Bag() {
  const { lines, gift, setQuantity } = useBag();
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
        <p className={styles.none}>Your bag is empty.</p>
      ) : (
        <>
          <div className={styles.middle}>
            <ul className={styles.lines}>
              {lines.map(({ id, quantity }) => {
                const { name, price } = getProduct(id);
                return (
                  <li key={id}>
                    <Image src={bagPictures[id]} alt="" sizes="110px" />
                    <div>
                      <b>{name}</b>
                      {id === 'sample-set' && <p className={styles.small}>One of each, 2 ml</p>}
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
                      {quantity >= MAX_QUANTITY && <p className={styles.small}>{MAX_QUANTITY} is the most per order</p>}
                    </div>
                    <span>{formatPrice(price * quantity)}</span>
                  </li>
                );
              })}
            </ul>
            <GiftBox sizes="400px" />
          </div>
          <div className={styles.total}>
            <p>
              <span>Total</span>
              <b>{formatPrice(bagTotal(lines, gift))}</b>
            </p>
            <p className={styles.small}>Free delivery in the Philippines</p>
            <Link className="btn" href="/checkout">
              Checkout
            </Link>
          </div>
        </>
      )}
    </Panel>
  );
}
