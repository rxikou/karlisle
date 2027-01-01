import Image from 'next/image';
import cap from '@/images/home/cap.webp';
import dune from '@/images/home/dune.webp';
import styles from './Story.module.css';

/** "Waves you can feel": the sand and the cap side by side. */
export function Story() {
  return (
    <section id="story" className={`${styles.story} section paper`}>
      <h2 className="left flat" data-reveal="words">
        Waves you can feel
      </h2>
      <p className="right flat" data-reveal="words">
        Every cap is carved with irregular waves. On each label, they take the shape of the place or plant behind the
        perfume.
      </p>
      <div className={`${styles.photo} ${styles.dune}`} data-reveal="photo">
        <Image
          src={dune}
          alt="A bottle of Ilocos on rippled sand, with a tall dune behind it"
          sizes="(max-width: 600px) 100vw, 60vw"
        />
      </div>
      <div className={`${styles.photo} ${styles.cap}`} data-reveal="photo">
        <Image src={cap} alt="A bottle cap up close, carved with irregular waves" sizes="(max-width: 600px) 75vw, 42vw" />
      </div>
    </section>
  );
}
