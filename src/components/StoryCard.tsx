import Image from 'next/image';
import Link from 'next/link';
import type { Story } from '@/data/journal';
import styles from './StoryCard.module.css';

export function StoryCard({ story: { slug, title, photo, alt } }: { story: Story }) {
  return (
    <Link className={styles.card} href={`/journal/${slug}`}>
      <span className={styles.frame}>
        <Image src={photo} alt={alt} sizes="(max-width: 900px) 52vw, 26vw" />
      </span>
      <div>
        <h3>{title}</h3>
        <span className="line">Read the story</span>
      </div>
    </Link>
  );
}
