import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { GIFT_PRICE, products, type ProductId } from '@/data/products';
import { MAX_MESSAGE, MAX_QUANTITY } from '@/lib/limits';

export interface BagLine {
  id: ProductId;
  quantity: number;
}

interface BagStore {
  lines: BagLine[];
  gift: boolean;
  /** What the gift card says. */
  message: string;
  add: (id: ProductId) => void;
  /** A quantity below 1 takes the line out of the bag. */
  setQuantity: (id: ProductId, quantity: number) => void;
  setGift: (gift: boolean) => void;
  setMessage: (message: string) => void;
  empty: () => void;
}

const EMPTY = { lines: [] as BagLine[], gift: false, message: '' };

/** The card has no separate lines. */
const cleanMessage = (message: unknown) =>
  typeof message === 'string' ? message.replace(/\s*\n\s*/g, ' ').slice(0, MAX_MESSAGE) : '';

const quantityOf = (lines: BagLine[], id: ProductId) => lines.find((line) => line.id === id)?.quantity ?? 0;

/** Only products and quantities are kept. Names and prices always come from the shop, never from the browser. */
export function cleanBag(saved: unknown): typeof EMPTY {
  const { lines, gift, message } = (saved ?? {}) as { lines?: unknown; gift?: unknown; message?: unknown };
  const kept = new Map<ProductId, number>();
  for (const line of Array.isArray(lines) ? lines : []) {
    const quantity = Math.trunc(Number(line?.quantity));
    if (products.has(line?.id) && quantity >= 1) kept.set(line.id, Math.min(MAX_QUANTITY, quantity));
  }
  return {
    lines: [...kept].map(([id, quantity]) => ({ id, quantity })),
    gift: gift === true,
    message: cleanMessage(message),
  };
}

export const useBag = create<BagStore>()(
  persist(
    (set, get) => ({
      ...EMPTY,
      add: (id) => get().setQuantity(id, quantityOf(get().lines, id) + 1),
      setQuantity: (id, quantity) =>
        set(({ lines }) => {
          if (quantity < 1) return { lines: lines.filter((line) => line.id !== id) };
          const next = { id, quantity: Math.min(MAX_QUANTITY, Math.trunc(quantity)) };
          return {
            lines: lines.some((line) => line.id === id)
              ? lines.map((line) => (line.id === id ? next : line))
              : [...lines, next],
          };
        }),
      setGift: (gift) => set({ gift }),
      setMessage: (message) => set({ message: cleanMessage(message) }),
      empty: () => set(EMPTY),
    }),
    {
      name: 'karlisle-bag',
      version: 1,
      partialize: ({ lines, gift, message }) => ({ lines, gift, message }),
      merge: (saved, current) => ({ ...current, ...cleanBag(saved) }),
    }
  )
);

export const countItems = (lines: BagLine[]) => lines.reduce((count, line) => count + line.quantity, 0);

export const bagTotal = (lines: BagLine[], gift: boolean) =>
  lines.reduce(
    (total, line) => total + products.get(line.id)!.price * line.quantity,
    gift && lines.length ? GIFT_PRICE : 0
  );
