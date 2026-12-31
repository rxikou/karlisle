import { useSyncExternalStore } from 'react';

const listen = (change: () => void) => {
  addEventListener('scroll', change, { passive: true });
  return () => removeEventListener('scroll', change);
};

/** The page has moved under the header. */
export const useScrolled = () => useSyncExternalStore(listen, () => scrollY > 24, () => false);

let stamped = false;
/** Further down, the logo closes into its stamp. The gap between the two points stops it flickering. */
const isStamped = () => (stamped = scrollY > 150 || (stamped && scrollY >= 70));
export const useStamped = () => useSyncExternalStore(listen, isStamped, () => false);
