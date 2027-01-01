import type { Metadata } from 'next';
import { Hero } from '@/components/home/Hero';
import { Journal } from '@/components/home/Journal';
import { Notes } from '@/components/home/Notes';
import { SampleSet } from '@/components/home/SampleSet';
import { Story } from '@/components/home/Story';
import { share } from '@/lib/share';

export const metadata: Metadata = { openGraph: share('Karlisle: six perfumes, one wave') };

export default function Home() {
  return (
    <>
      <Hero />
      <Story />
      <Notes />
      <Journal />
      <SampleSet />
    </>
  );
}
