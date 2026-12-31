'use client';

import { usePathname } from 'next/navigation';
import { useEffect, useRef, type ComponentProps } from 'react';
import { useUi, type PanelName } from '@/store/uiStore';
import styles from './Panel.module.css';

/** The menu and the bag: dialogs that fade in and out. */
export function Panel({ name, className = '', children, ...rest }: ComponentProps<'dialog'> & { name: PanelName }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const open = useUi((state) => state.panel === name);
  const closePanel = useUi((state) => state.closePanel);
  const pathname = usePathname();

  useEffect(() => {
    if (open) dialog.current!.showModal();
    else dialog.current!.close();
  }, [open]);

  // Closes once the next page is there, so the old one does not show again for a moment
  useEffect(() => () => closePanel(name), [closePanel, name, pathname]);

  return (
    <dialog
      {...rest}
      ref={dialog}
      className={`${styles.panel} ${className}`}
      onClose={() => closePanel(name)}
      onClick={(event) => {
        const link = (event.target as Element).closest('a');
        const staysHere = link?.pathname === location.pathname;
        const beside = event.target === event.currentTarget && event.clientX < event.currentTarget.offsetLeft;
        if (beside || staysHere) closePanel(name);
      }}
    >
      {children}
    </dialog>
  );
}
