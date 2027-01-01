import styles from './PageHead.module.css';

/** The large title of a page with its first words beside it. */
export function PageHead({ title, intro }: { title: string; intro: string }) {
  return (
    <header className={styles.head}>
      <h1 className="flat">{title}</h1>
      <p className="flat">{intro}</p>
    </header>
  );
}
