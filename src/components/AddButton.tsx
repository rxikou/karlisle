'use client';

import { useEffect, useRef, useState } from 'react';
import { getProduct, type ProductId } from '@/data/products';
import { MAX_QUANTITY } from '@/lib/limits';
import { useBag } from '@/store/bagStore';
import { useUi } from '@/store/uiStore';

export function AddButton({ id }: { id: ProductId }) {
  const { name } = getProduct(id);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  // The button says "Added" for a moment. Its width is kept, so nothing beside it moves
  const [width, setWidth] = useState<number>();
  const added = width !== undefined;

  useEffect(() => () => clearTimeout(timer.current), []);

  return (
    <button
      type="button"
      className="btn"
      data-on={added || undefined}
      style={{ minWidth: width }}
      onClick={(event) => {
        const { lines, add } = useBag.getState();
        const full = lines.some((line) => line.id === id && line.quantity >= MAX_QUANTITY);
        add(id);
        useUi.getState().say(full ? `Your bag already has ${MAX_QUANTITY} ${name}, the most per order` : `${name} added to bag`);
        useUi.getState().openPanel('bag');
        if (full) return;
        setWidth(event.currentTarget.getBoundingClientRect().width);
        clearTimeout(timer.current);
        timer.current = setTimeout(() => setWidth(undefined), 1500);
      }}
    >
      {added ? 'Added' : 'Add to bag'}
      <span className="sr">: {name}</span>
    </button>
  );
}
