import type { Metadata } from 'next';
import Image from 'next/image';
import { notFound } from 'next/navigation';
import { BuyRow } from '@/components/BuyRow';
import { Picture } from '@/components/Picture';
import { StoryCard } from '@/components/StoryCard';
import { galleries } from '@/data/galleries';
import { findStory, stories } from '@/data/journal';
import { getPerfume, perfumes } from '@/data/perfumes';
import { bottles } from '@/data/pictures';
import styles from './page.module.css';

export const dynamicParams = false;
export const generateStaticParams = () => stories.map(({ slug }) => ({ slug }));

export async function generateMetadata({ params }: PageProps<'/journal/[slug]'>): Promise<Metadata> {
  const story = findStory((await params).slug);
  return story ? { title: story.title, description: story.intro } : {};
}

export default async function StoryPage({ params }: PageProps<'/journal/[slug]'>) {
  const story = findStory((await params).slug);
  if (!story) notFound();
  const perfume = getPerfume(story.perfume);

  return (
    <>
      <article className="paper">
        <header className={styles.head}>
          <h1 className="flat">{story.title}</h1>
          <p className="flat">{story.intro}</p>
        </header>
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
          <section key={part.title} className={styles.part}>
            <h2 className="flat">{part.title}</h2>
            <div className={`${styles.text} flat`}>
              {part.text.map((text) => (
                <p key={text}>{text}</p>
              ))}
            </div>
            {part.numbers && (
              <ul className={`${styles.numbers} flat`}>
                {part.numbers.map(({ value, text }) => (
                  <li key={value}>
                    <b>{value}</b> <span>{text}</span>
                  </li>
                ))}
              </ul>
            )}
            {part.labels && (
              <ul className={styles.labels}>
                {perfumes.map(({ slug, name }) => (
                  <li key={slug}>
                    <Image src={galleries[slug].label} alt={`The pattern on the ${name} label`} sizes="(max-width: 900px) 46vw, 31vw" />
                    <span>{name}</span>
                  </li>
                ))}
              </ul>
            )}
          </section>
        ))}
        <aside className={styles.part} aria-labelledby="sources">
          <h2 id="sources" className="flat">
            {story.slug === 'from-a-wave-to-a-bottle-cap' ? 'Thanks to' : 'Where this comes from'}
          </h2>
          <ul className={`${styles.sources} flat`}>
            {story.sources.map(({ name, href }) => (
              <li key={href}>
                <a href={href}>{name}</a>
              </li>
            ))}
          </ul>
        </aside>
      </article>

      <section className={`${styles.perfume} paper`} aria-labelledby="perfume">
        <div className={styles.bottle} data-cutout>
          <Image src={bottles[perfume.slug]} alt="" sizes="(max-width: 900px) 58vw, 40vw" />
        </div>
        <div className="flat">
          <h2 id="perfume">{perfume.name}</h2>
          <p>{perfume.summary}</p>
          <BuyRow perfume={perfume} />
        </div>
      </section>

      <section className={`${styles.more} paper`}>
        <h2 className="flat">More from the journal</h2>
        <div>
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
