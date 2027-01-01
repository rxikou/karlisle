import { useSyncExternalStore } from 'react';

const never = () => () => {};

/** False on the server and during the first render. After that the bag from the browser can be shown. */
export const useHydrated = () => useSyncExternalStore(never, () => true, () => false);
