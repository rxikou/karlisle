import type { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { GiftCard } from '@/components/GiftCard';
import { Summary } from '@/components/Summary';
import { galleries } from '@/data/galleries';
import { findPerfume } from '@/data/perfumes';
import type { ProductId } from '@/data/products';
import box from '@/images/buying/box.webp';
import { findOrder } from '@/lib/orderStore';
import styles from './page.module.css';

/** The link is private: search engines skip it, and other sites never see it. */
export const metadata: Metadata = {
  title: 'Your order',
  robots: { index: false, follow: false },
  referrer: 'no-referrer',
};

const SIZES = '(max-width: 900px) 100vw, 56vw';

export default async function OrderPage({ params }: PageProps<'/order/[token]'>) {
  const order = await findOrder((await params).token);
  if (!order) notFound();
  const first = findPerfume(order.items[0].productId);

  return (
    <section className={`${styles.order} paper`}>
      <div className={`${styles.say} flat`}>
        <h1>Thank you</h1>
        <p>
          Your order is in. In a real shop we would start packing it now. This one is a demo, so nothing will be sent.
        </p>
        <p className={styles.number}>Order K-{1000 + order.id}</p>
        <Link className="btn" href="/">
          Back to the perfumes
        </Link>
      </div>
      <div className={styles.picture}>
        {order.gift ? (
          <GiftCard message={order.message} sizes={SIZES} />
        ) : first ? (
          <Image src={galleries[first.slug].sun} alt={`A bottle of ${first.name} in low sun`} sizes={SIZES} />
        ) : (
          <Image className={styles.box} src={box} alt="The sample set in its open box" sizes={SIZES} />
        )}
      </div>
      <div className={`${styles.list} flat`}>
        <h2>What you ordered</h2>
        <Summary
          lines={order.items.map(({ productId, ...item }) => ({ ...item, id: productId as ProductId }))}
          gift={order.gift}
          total={order.total}
        />
      </div>
    </section>
  );
}
