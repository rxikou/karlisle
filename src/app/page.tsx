import { Hero } from '@/components/home/Hero';
import { Journal } from '@/components/home/Journal';
import { Notes } from '@/components/home/Notes';
import { SampleSet } from '@/components/home/SampleSet';
import { Story } from '@/components/home/Story';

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
