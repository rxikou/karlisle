'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import type { ComponentProps } from 'react';

type Props = Omit<ComponentProps<typeof Link>, 'href' | 'onClick' | 'aria-current'> & { href: string };

/** A link in the header, menu or footer. It marks the page you are on. Choosing that page again goes back to its top,
 *  and choosing a part of it goes to that part, also when the address already names it. */
export function PageLink({ href, ...rest }: Props) {
  const pathname = usePathname();
  const [page, part] = href.split('#');
  const here = pathname === page;
  return (
    <Link
      {...rest}
      href={href}
      aria-current={here && !part ? 'page' : undefined}
      onClick={(event) => {
        if (!here || event.metaKey || event.ctrlKey || event.shiftKey) return;
        event.preventDefault();
        if (location.pathname + location.hash !== href) history.pushState(null, '', href);
        // Under the menu the page moves at once. Closing the menu would stop a smooth scroll half way
        const behavior = event.currentTarget.closest('dialog') ? 'instant' : 'auto';
        if (part) document.getElementById(part)?.scrollIntoView({ behavior });
        else scrollTo({ top: 0, behavior });
      }}
    />
  );
}
