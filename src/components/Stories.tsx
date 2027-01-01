import Link from 'next/link';
import { stories } from '@/data/journal';
import photo from '@/images/home/lead.webp';
import tall from '@/images/home/lead-tall.webp';
import { Picture } from './Picture';
import { StoryCard } from './StoryCard';
import styles from './Stories.module.css';

/** The three stories: one photo across the page and two smaller ones under it. On the home page and in the journal. */
export function Stories({ page }: { page?: boolean }) {
  const [lead, ...rest] = stories;
  const Title = page ? 'h2' : 'h3';
  return (
    <>
      <Link className={styles.lead} href={`/journal/${lead.slug}`}>
        <Picture
          first={page}
          alt="A bottle of Ylang Sunrise in window light, with its shadow on a plain wall"
          wide={photo}
          wideSizes="100vw"
          tall={tall}
          tallSizes="100vw"
        />
        <div>
          <Title>{lead.title}</Title>
          {page && <p>{lead.intro}</p>}
          <span className="line">Read the story</span>
        </div>
      </Link>
      <div className={styles.pair}>
        {rest.map((story) => (
          <StoryCard key={story.slug} story={story} page={page} />
        ))}
      </div>
    </>
  );
}
