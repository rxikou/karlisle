import type { Metadata } from 'next';
import { PageHead } from '@/components/PageHead';
import { Stories } from '@/components/Stories';
import { JOURNAL_INTRO } from '@/data/journal';

export const metadata: Metadata = {
  title: 'Journal',
  description: `Three short stories by Karlisle. ${JOURNAL_INTRO}`,
};

export default function JournalPage() {
  return (
    <section className="paper">
      <PageHead title="Journal" intro={JOURNAL_INTRO} />
      <Stories page />
    </section>
  );
}
