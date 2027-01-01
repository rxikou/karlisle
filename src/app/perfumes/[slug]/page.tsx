import type { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import type { CSSProperties } from 'react';
import { AddButton } from '@/components/AddButton';
import { Picture } from '@/components/Picture';
import { Sundial } from '@/components/Sundial';
import { galleries } from '@/data/galleries';
import { findPerfume, perfumes, slugs } from '@/data/perfumes';
import { bottles, sharePictures } from '@/data/pictures';
import { GIFT_PRICE, getProduct } from '@/data/products';
import { formatPrice } from '@/lib/money';
import { share } from '@/lib/share';
import styles from './page.module.css';

export const dynamicParams = false;
export const generateStaticParams = () => slugs.map((slug) => ({ slug }));

export async function generateMetadata({ params }: PageProps<'/perfumes/[slug]'>): Promise<Metadata> {
  const perfume = findPerfume((await params).slug);
  if (!perfume) return {};
  return {
    title: perfume.name,
    description: `${perfume.name} by Karlisle. ${perfume.summary}. 50 ml.`,
    openGraph: share(perfume.name, sharePictures[perfume.slug], `${perfume.name} bottle`),
  };
}

export default async function PerfumePage({ params }: PageProps<'/perfumes/[slug]'>) {
  const perfume = findPerfume((await params).slug);
  if (!perfume) notFound();

  const { slug, name, story, label, photos } = perfume;
  const gallery = galleries[slug];
  const at = perfumes.indexOf(perfume);
  const others = [...perfumes.slice(at + 1), ...perfumes.slice(0, at)];
  const price = (
    <span>
      {formatPrice(getProduct(slug).price)} <small>50 ml</small>
    </span>
  );

  return (
    <>
      <section className={`${styles.top} paper`}>
        <ul className={styles.photos} tabIndex={0} aria-label={`Pictures of ${name}`}>
          <li className={styles.wide}>
            <Picture
              first
              alt={`${name} ${photos.wide}`}
              wide={gallery.wide}
              wideSizes="66vw"
              tall={gallery.tall}
              tallSizes="92vw"
            />
          </li>
          <li data-reveal="photo">
            <Image src={gallery.sun} alt={`${name} in low sun, with a long shadow in front of it`} sizes="(max-width: 900px) 92vw, 33vw" />
          </li>
          <li data-reveal="photo" style={{ '--i': 1 } as CSSProperties}>
            <Image src={gallery.above} alt={`${name} ${photos.above}`} sizes="(max-width: 900px) 92vw, 41vw" />
          </li>
          <li className={styles.wide} data-reveal="photo">
            <Image src={gallery.open} alt={`An open bottle of ${name} with its carved cap beside it`} sizes="(max-width: 900px) 92vw, 66vw" />
          </li>
        </ul>
        <div className={styles.buying}>
          <div className="flat">
            <h1>{name}</h1>
            <p>{story}</p>
          </div>
          <div className={`${styles.choice} flat`}>
            <ul className={styles.facts}>
              <li>Free delivery in the Philippines</li>
              <li>Gift wrapping and a card, {formatPrice(GIFT_PRICE)} in your bag</li>
              <li>
                <Link className="link" href="/sample-set">
                  Try it first in the sample set
                </Link>
              </li>
            </ul>
            <div className="buy">
              {price}
              <AddButton id={slug} />
            </div>
          </div>
        </div>
      </section>

      <Sundial key={slug} slug={slug} />

      <section className={`${styles.label} section paper`}>
        {/* The same picture twice: scrolling takes the light from one side to the other */}
        <div className={`${styles.print} left`} data-reveal="photo">
          <Image src={gallery.print} alt={`The ${name} label up close, printed in two colors on rough paper`} sizes="(max-width: 900px) 92vw, 57vw" />
          <Image src={gallery.printRight} alt="" sizes="(max-width: 900px) 92vw, 57vw" />
        </div>
        <div className="right flat" data-reveal="words">
          <h2>{label.title}</h2>
          <p>{label.text}</p>
          <Link className="line" href="/journal/from-a-wave-to-a-bottle-cap#labels">
            See all six labels
          </Link>
        </div>
      </section>

      <section className={`${styles.others} paper`}>
        <h2 className="flat" data-reveal="words">
          The other five
        </h2>
        <ul tabIndex={0} aria-label="The other five perfumes">
          {others.map((other, i) => (
            <li key={other.slug} data-reveal="words" style={{ '--i': i } as CSSProperties}>
              <Link href={`/perfumes/${other.slug}`}>
                <div className={styles.bottle}>
                  <Image src={bottles[other.slug]} alt="" sizes="(max-width: 900px) 56vw, 32vw" />
                </div>
                <h3 className="draw">{other.name}</h3>
                <p>{other.summary}</p>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      {/* Phones: price and button stay at the bottom of the screen */}
      <div className={styles.bar} data-buy-bar>
        {price}
        <AddButton id={slug} />
      </div>
    </>
  );
}
