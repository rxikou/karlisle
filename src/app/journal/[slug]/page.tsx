import type { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import type { CSSProperties } from 'react';
import { BuyRow } from '@/components/BuyRow';
import { PageHead } from '@/components/PageHead';
import { Picture } from '@/components/Picture';
import { StoryCard } from '@/components/StoryCard';
import { galleries } from '@/data/galleries';
import { findStory, stories } from '@/data/journal';
import { getPerfume, perfumes } from '@/data/perfumes';
import { bottles } from '@/data/pictures';
import { share } from '@/lib/share';
import styles from './page.module.css';

export const dynamicParams = false;
export const generateStaticParams = () => stories.map(({ slug }) => ({ slug }));

export async function generateMetadata({ params }: PageProps<'/journal/[slug]'>): Promise<Metadata> {
  const story = findStory((await params).slug);
  if (!story) return {};
  const { title, intro, cover } = story;
  return { title, description: intro, openGraph: share(title, cover.share, cover.alt) };
}

export default async function StoryPage({ params }: PageProps<'/journal/[slug]'>) {
  const story = findStory((await params).slug);
  if (!story) notFound();
  const perfume = getPerfume(story.perfume);

  return (
    <>
      <article className="paper">
        <PageHead title={story.title} intro={story.intro} />
        <div className={styles.cover}>
          <Picture
            first
            alt={story.cover.alt}
            wide={story.cover.wide}
            wideSizes="92vw"
            tall={story.cover.tall}
            tallSizes="92vw"
          />
        </div>
        {story.parts.map((part) => (
          <section key={part.title} id={part.labels && 'labels'} className={styles.part}>
            <h2 className="flat" data-reveal="words">
              {part.title}
            </h2>
            <div className={`${styles.text} flat`} data-reveal="words">
              {part.text.map((text) => (
                <p key={text}>{text}</p>
              ))}
            </div>
            {part.numbers && (
              <ul className={`${styles.numbers} flat`}>
                {part.numbers.map(({ value, text }, i) => (
                  <li key={value} data-reveal="words" style={{ '--i': i } as CSSProperties}>
                    <b>{value}</b> <span>{text}</span>
                  </li>
                ))}
              </ul>
            )}
            {part.labels && (
              <ul className={styles.labels}>
                {perfumes.map(({ slug, name }, i) => (
                  <li key={slug}>
                    <div data-reveal="photo" style={{ '--i': i % 3 } as CSSProperties}>
                      <Image src={galleries[slug].label} alt={`The pattern on the ${name} label`} sizes="(max-width: 900px) 46vw, 31vw" />
                    </div>
                    <span>{name}</span>
                  </li>
                ))}
              </ul>
            )}
          </section>
        ))}
        <aside className={styles.part} aria-labelledby="sources">
          <h2 id="sources" className="flat" data-reveal="words">
            {story.slug === 'from-a-wave-to-a-bottle-cap' ? 'Thanks to' : 'Where this comes from'}
          </h2>
          <ul className={`${styles.sources} flat`} data-reveal="words">
            {story.sources.map(({ name, href }) => (
              <li key={href}>
                <a className="link" href={href}>
                  {name}
                </a>
              </li>
            ))}
          </ul>
        </aside>
      </article>

      <section className={`${styles.perfume} paper`} aria-labelledby="perfume">
        <div className={styles.bottle} data-cutout data-reveal="words">
          <Image src={bottles[perfume.slug]} alt="" sizes="(max-width: 900px) 58vw, 40vw" />
        </div>
        <div className="flat" data-reveal="words">
          <h2 id="perfume">{perfume.name}</h2>
          <p>{perfume.summary}</p>
          <BuyRow perfume={perfume} />
        </div>
      </section>

      <section className={`${styles.more} paper`}>
        <div className={`${styles.heading} flat`} data-reveal="words">
          <h2>More from the journal</h2>
          <Link className="line" href="/journal">
            All stories
          </Link>
        </div>
        <div className={styles.cards}>
          {stories
            .filter((other) => other !== story)
            .map((other) => (
              <StoryCard key={other.slug} story={other} />
            ))}
        </div>
      </section>
    </>
  );
}
