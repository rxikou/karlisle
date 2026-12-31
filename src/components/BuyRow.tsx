import Link from 'next/link';
import type { Perfume } from '@/data/perfumes';
import { getProduct } from '@/data/products';
import { formatPrice } from '@/lib/money';
import { AddButton } from './AddButton';

/** Price, "Add to bag" and "See more" for one perfume. */
export function BuyRow({ perfume: { slug, name } }: { perfume: Perfume }) {
  return (
    <div className="buy">
      <span>{formatPrice(getProduct(slug).price)}</span>
      <div className="two">
        <AddButton key={slug} id={slug} />
        <Link className="line" href={`/perfumes/${slug}`}>
          See more<span className="sr"> about {name}</span>
        </Link>
      </div>
    </div>
  );
}
