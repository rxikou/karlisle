'use client';

import Image from 'next/image';
import { useEffect, useRef } from 'react';
import cap from '@/images/home/cap.webp';
import dune from '@/images/home/dune.webp';
import styles from './Story.module.css';

/** "Waves you can feel": the photos open once from a wave-shaped edge, when enough of them can be seen. */
export function Story() {
  const section = useRef<HTMLElement>(null);

  useEffect(() => {
    const seen = new IntersectionObserver(
      (entries) => {
        for (const { isIntersecting, target } of entries) {
          if (!isIntersecting) continue;
          (target as HTMLElement).dataset.reveal = 'in';
          seen.unobserve(target);
        }
      },
      { rootMargin: '0px 0px -12% 0px', threshold: 0.15 }
    );
    for (const part of section.current!.children) {
      if (part.getBoundingClientRect().top < innerHeight) continue; // already on screen: hiding it now would blink
      (part as HTMLElement).dataset.reveal = 'wait';
      seen.observe(part);
    }
    return () => seen.disconnect();
  }, []);

  return (
    <section ref={section} id="story" className={`${styles.story} section paper`}>
      <h2 className="left flat">Waves you can feel</h2>
      <p className="right flat">
        Every cap is carved with irregular waves. On each label, they take the shape of the place or plant behind the
        perfume.
      </p>
      <div className={`${styles.photo} ${styles.dune}`}>
        <Image
          src={dune}
          alt="A bottle of Ilocos on rippled sand, with a tall dune behind it"
          sizes="(max-width: 600px) 100vw, 60vw"
        />
      </div>
      <div className={`${styles.photo} ${styles.cap}`}>
        <Image src={cap} alt="A bottle cap up close, carved with irregular waves" sizes="(max-width: 600px) 75vw, 42vw" />
      </div>
    </section>
  );
}
