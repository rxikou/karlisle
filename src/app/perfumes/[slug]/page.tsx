import type { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { AddButton } from '@/components/AddButton';
import { Picture } from '@/components/Picture';
import { galleries } from '@/data/galleries';
import { findPerfume, perfumes, slugs } from '@/data/perfumes';
import { bottles } from '@/data/pictures';
import { GIFT_PRICE, getProduct } from '@/data/products';
import { formatPrice } from '@/lib/money';
import styles from './page.module.css';

const WHEN = ['The first minutes', 'The next few hours', 'Into the evening'];

export const dynamicParams = false;
export const generateStaticParams = () => slugs.map((slug) => ({ slug }));

export async function generateMetadata({ params }: PageProps<'/perfumes/[slug]'>): Promise<Metadata> {
  const perfume = findPerfume((await params).slug);
  if (!perfume) return {};
  return {
    title: perfume.name,
    description: `${perfume.name} by Karlisle: ${perfume.summary.toLowerCase()}. 50 ml.`,
  };
}

export default async function PerfumePage({ params }: PageProps<'/perfumes/[slug]'>) {
  const perfume = findPerfume((await params).slug);
  if (!perfume) notFound();

  const { slug, name, story, notes, label, photos } = perfume;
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
          <li>
            <Image src={gallery.sun} alt={`${name} in low sun, with a long shadow in front of it`} sizes="(max-width: 900px) 92vw, 33vw" />
          </li>
          <li>
            <Image src={gallery.above} alt={`${name} ${photos.above}`} sizes="(max-width: 900px) 92vw, 41vw" />
          </li>
          <li className={styles.wide}>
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
                <Link className="draw" href="/#set">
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

      <section className={`${styles.notes} paper`}>
        <h2 className="flat">How it changes as you wear it</h2>
        <ol>
          {notes.map((note, i) => (
            <li key={note.name} className="flat">
              <h3>{note.name}</h3>
              <p>
                <b>{WHEN[i]}</b> {note.text}
              </p>
            </li>
          ))}
        </ol>
      </section>

      <section className={`${styles.label} section paper`}>
        <div className="left">
          <Image src={gallery.label} alt={`The pattern on the ${name} label`} sizes="(max-width: 900px) 92vw, 57vw" />
        </div>
        <div className="right flat">
          <h2>{label.title}</h2>
          <p>{label.text}</p>
        </div>
      </section>

      <section className={`${styles.others} paper`}>
        <h2 className="flat">The other five</h2>
        <ul tabIndex={0} aria-label="The other five perfumes">
          {others.map((other) => (
            <li key={other.slug}>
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
