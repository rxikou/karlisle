'use client';

import Image from 'next/image';
import { useLayoutEffect, useRef } from 'react';
import gift from '@/images/buying/gift.webp';
import styles from './Gift.module.css';

const LARGEST = 5.6;
const SMALLEST = 2.8;

/** The wrapped box with its card. The message starts large and gets smaller until it fits. */
export function GiftCard({ message, hint, sizes }: { message: string; hint?: string; sizes: string }) {
  const words = useRef<HTMLParagraphElement>(null);

  useLayoutEffect(() => {
    const p = words.current!;
    const fit = () => {
      if (!p.clientWidth) return;
      // Measured in cqw, hundredths of the picture's width, so it also fits on other screens
      for (let size = LARGEST; size >= SMALLEST; size -= 0.2) {
        p.style.fontSize = `${size}cqw`;
        if (p.scrollHeight <= p.clientHeight + 1) break;
      }
    };
    fit();
    document.fonts.ready.then(fit);
    const watch = new ResizeObserver(fit); // the bag is closed at first, and then nothing can be measured
    watch.observe(p);
    return () => watch.disconnect();
  }, [message]);

  return (
    <figure className={styles.card}>
      <Image src={gift} alt="A box wrapped in waved paper with black ribbon, and a card" sizes={sizes} />
      <p ref={words} data-empty={!message || undefined}>
        <span>{message || hint}</span>
      </p>
    </figure>
  );
}
