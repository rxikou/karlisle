'use client';

import { useUi } from '@/store/uiStore';

export function Status() {
  return (
    <p className="sr" role="status">
      {useUi((state) => state.message)}
    </p>
  );
}
