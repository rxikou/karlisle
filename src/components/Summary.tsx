import Image from 'next/image';
import { bagPictures } from '@/data/pictures';
import { GIFT_PRICE, type ProductId } from '@/data/products';
import { formatPrice } from '@/lib/money';
import styles from './Summary.module.css';

export interface SummaryLine {
  id: ProductId;
  name: string;
  price: number;
  quantity: number;
}

/** What is in the order and what it costs. At checkout and on the order page. */
export function Summary({ lines, gift, total }: { lines: SummaryLine[]; gift: boolean; total: number }) {
  return (
    <div>
      <ul className={styles.lines}>
        {lines.map(({ id, name, price, quantity }) => (
          <li key={id}>
            <Image src={bagPictures[id]} alt="" sizes="110px" />
            <div>
              <b>
                {name}
                {quantity > 1 && ` × ${quantity}`}
              </b>
              {id === 'sample-set' && <p>One of each, 2 ml</p>}
            </div>
            <span>{formatPrice(price * quantity)}</span>
          </li>
        ))}
      </ul>
      <dl className={styles.costs}>
        {gift && (
          <div>
            <dt>Gift wrapping and card</dt>
            <dd>{formatPrice(GIFT_PRICE)}</dd>
          </div>
        )}
        <div>
          <dt>Delivery</dt>
          <dd>Free</dd>
        </div>
        <div className={styles.total}>
          <dt>Total</dt>
          <dd>{formatPrice(total)}</dd>
        </div>
      </dl>
    </div>
  );
}
