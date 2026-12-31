import { NAME, STAMP } from './logoPaths';
import styles from './Logo.module.css';

/** The wide logo in two pieces. With "stamped" the name fades and the round stamp glides to the middle. */
export function Logo({ stamped }: { stamped: boolean }) {
  return (
    <span className={styles.logo} data-stamped={stamped || undefined} aria-hidden="true">
      <svg className={styles.stamp} viewBox="0 0 1000 1000">
        <path d={STAMP} />
      </svg>
      <svg className={styles.name} viewBox="1856 0 5187 1319">
        <path transform="translate(1855.9 302.9)" d={NAME} />
      </svg>
    </span>
  );
}
