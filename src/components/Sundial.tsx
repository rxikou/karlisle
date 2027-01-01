'use client';

import Image from 'next/image';
import { useEffect, useRef, useState } from 'react';
import { filmHours, frameUrl, hours } from '@/data/hours';
import { getPerfume, type Slug } from '@/data/perfumes';
import { clock, untilBest } from '@/lib/dial';
import { startSundial } from '@/lib/sundial';
import styles from './Sundial.module.css';

/** Where each step is on screen, as parts of the scroll. */
const STEPS = [
  [0, 0.12],
  [0.15, 0.27],
  [0.34, 0.5],
  [0.55, 0.67],
  [0.7, 0.82],
  [0.86, 1],
];

/** When to wear a perfume, and how it changes. The bottle is a sundial: scrolling moves the sun, and its shadow points at the hour. */
export function Sundial({ slug }: { slug: Slug }) {
  const section = useRef<HTMLElement>(null);
  const [now, setNow] = useState('');
  const { name, notes } = getPerfume(slug);
  const { why, later, waiting, ...day } = hours[slug];
  const when = ['The first minutes', 'The next few hours', later];
  const frames = filmHours(slug);

  useEffect(() => {
    const tell = () => {
      const time = new Date();
      setNow(untilBest(time.getHours() + time.getMinutes() / 60, hours[slug].best));
    };
    tell();
    const timer = setInterval(tell, 60_000);
    return () => clearInterval(timer);
  }, [slug]);

  useEffect(() => {
    const less = matchMedia('(prefers-reduced-motion: reduce)');
    // Phones get every second frame, which is half the download
    const phone = matchMedia('(max-width: 900px)').matches;
    const film = filmHours(slug)
      .map((hour, i) => ({ hour, url: frameUrl(slug, i) }))
      .filter((_, i) => !phone || i % 2 === 0);
    let stop = () => {};
    const start = () => {
      stop();
      stop = less.matches
        ? () => {}
        : startSundial(section.current!, {
            day: hours[slug],
            frames: film.map(({ hour }) => hour),
            urls: film.map(({ url }) => url),
          });
    };
    start();
    less.addEventListener('change', start);
    return () => {
      less.removeEventListener('change', start);
      stop();
    };
  }, [slug]);

  const steps = [
    ...waiting.map((wait) => ({ title: wait.title, text: wait.text, when: '' })),
    { title: 'Put it on now', text: why, when: '' },
    ...notes.map((note, i) => ({ title: note.name, text: note.text, when: when[i] })),
  ];

  return (
    <section ref={section} className={styles.sundial} aria-labelledby="when">
      {/* Everything at once, for screen readers. The same words come and go on the film */}
      <div className="sr">
        <h2 id="when">When to wear {name}, and how it changes</h2>
        <p>
          Put it on at {clock(day.best)}. {why} {now}
        </p>
        <ol>
          {notes.map((note, i) => (
            <li key={note.name}>
              {when[i]}: {note.name}. {note.text}
            </li>
          ))}
        </ol>
      </div>
      <div className={styles.stage} aria-hidden="true">
        <Image src={frameUrl(slug, frames.indexOf(day.best))} alt="" width={2688} height={1408} sizes="100vw" />
        <canvas />
        <div className={styles.shade} />
        <div className={styles.telling}>
          <p className={styles.clock} data-clock>
            {clock(day.from)}
          </p>
          <ol>
            {steps.map(({ title, text, when }, i) => (
              <li key={title} data-from={STEPS[i][0]} data-to={STEPS[i][1]} data-waiting={i < 2 || undefined} data-on={i === 0 || undefined}>
                <h3>
                  {i === 2 ? (
                    <>
                      <span className={styles.moving}>Put it on now</span>
                      <span className={styles.still}>Put it on at {clock(day.best)}</span>
                    </>
                  ) : (
                    title
                  )}
                </h3>
                <p>
                  {when && <b>{when}. </b>}
                  {text}
                </p>
                {i === 2 && <p className={styles.now}>{now}</p>}
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
