import Image from 'next/image';
import Link from 'next/link';
import type { Story } from '@/data/journal';
import styles from './StoryCard.module.css';

/** A photo and a title. In the journal it also shows the first words of the story. */
export function StoryCard({ story: { slug, title, intro, photo, alt }, page }: { story: Story; page?: boolean }) {
  const Title = page ? 'h2' : 'h3';
  return (
    <Link className={styles.card} href={`/journal/${slug}`}>
      <span className={styles.frame}>
        <Image src={photo} alt={alt} sizes="(max-width: 900px) 52vw, 26vw" />
      </span>
      <div>
        <Title>{title}</Title>
        {page && <p>{intro}</p>}
        <span className="line">Read the story</span>
      </div>
    </Link>
  );
}
