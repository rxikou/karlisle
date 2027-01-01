'use client';

import { usePathname } from 'next/navigation';
import type { ReactNode } from 'react';

/** Checkout is a quiet page: no menu, no moving waves and no big footer. */
export const useAtCheckout = () => usePathname() === '/checkout';

export function ShopOnly({ children, instead = null }: { children: ReactNode; instead?: ReactNode }) {
  return useAtCheckout() ? instead : children;
}
