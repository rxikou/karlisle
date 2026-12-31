import Link from 'next/link';
import { Picture } from '@/components/Picture';
import { StoryCard } from '@/components/StoryCard';
import { stories } from '@/data/journal';
import photo from '@/images/home/lead.webp';
import tall from '@/images/home/lead-tall.webp';
import styles from './Journal.module.css';

export function Journal() {
  const [lead, ...rest] = stories;
  return (
    <section id="journal" className={`${styles.journal} paper`}>
      <div className={`${styles.head} section`}>
        <h2 className="left flat">Journal</h2>
        <p className="right flat">Each perfume starts from a place or a plant in the Philippines.</p>
      </div>
      <Link className={styles.lead} href={`/journal/${lead.slug}`}>
        <Picture
          alt="A bottle of Ylang Sunrise in window light, with its shadow on a plain wall"
          wide={photo}
          wideSizes="100vw"
          tall={tall}
          tallSizes="100vw"
        />
        <div>
          <h3>{lead.title}</h3>
          <span className="line">Read the story</span>
        </div>
      </Link>
      <div className={styles.pair}>
        {rest.map((story) => (
          <StoryCard key={story.slug} story={story} />
        ))}
      </div>
    </section>
  );
}
