import { Stories } from '@/components/Stories';
import { JOURNAL_INTRO } from '@/data/journal';
import styles from './Journal.module.css';

export function Journal() {
  return (
    <section id="journal" className="paper">
      <div className={`${styles.head} section`}>
        <h2 className="left flat" data-reveal="words">
          Journal
        </h2>
        <p className="right flat" data-reveal="words">
          {JOURNAL_INTRO}
        </p>
      </div>
      <Stories />
    </section>
  );
}
