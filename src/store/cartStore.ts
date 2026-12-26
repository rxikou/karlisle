import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { MAX_QUANTITY } from '@/lib/limits';

export interface CartItemType {
  id: string;
  slug?: string;
  name: string;
  brand?: string;
  price: number;
  imageUrl: string;
  size?: string;
  quantity: number;
}

interface CartStore {
  items: CartItemType[];
  addItem: (item: Omit<CartItemType, 'quantity'>, quantity?: number) => void;
  removeItem: (id: string, size?: string) => void;
  updateQuantity: (id: string, quantity: number, size?: string) => void;
  clearCart: () => void;
  getTotal: () => number;
  getItemCount: () => number;
}

// Two sizes of one perfume are two separate lines.
const isLine = (item: CartItemType, id: string, size?: string) =>
  item.id === id && item.size === size;

const clampQuantity = (quantity: number) =>
  Math.min(MAX_QUANTITY, Math.max(1, Math.trunc(quantity) || 1));

/** Bags saved before version 1 could hold the free vial at the full bottle price. */
export function migrateCart(saved: unknown): { items: CartItemType[] } {
  const items = (saved as { items?: CartItemType[] } | null)?.items ?? [];
  return {
    items: items
      .filter((item) => item.size !== '2ml Discovery Vial')
      .map((item) => ({ ...item, quantity: clampQuantity(item.quantity) })),
  };
}

export const useCartStore = create<CartStore>()(
  persist(
    (set, get) => ({
      items: [],
      addItem: (item, quantity = 1) => {
        set((state) => {
          if (state.items.some((i) => isLine(i, item.id, item.size))) {
            return {
              items: state.items.map((i) =>
                isLine(i, item.id, item.size)
                  ? { ...i, quantity: clampQuantity(i.quantity + quantity) }
                  : i
              ),
            };
          }
          return { items: [...state.items, { ...item, quantity: clampQuantity(quantity) }] };
        });
      },
      removeItem: (id, size) => {
        set((state) => ({
          items: state.items.filter((item) => !isLine(item, id, size)),
        }));
      },
      updateQuantity: (id, quantity, size) => {
        set((state) => ({
          items: state.items.map((item) =>
            isLine(item, id, size) ? { ...item, quantity: clampQuantity(quantity) } : item
          ),
        }));
      },
      clearCart: () => set({ items: [] }),
      getTotal: () => {
        return get().items.reduce((total, item) => total + item.price * item.quantity, 0);
      },
      getItemCount: () => {
        return get().items.reduce((count, item) => count + item.quantity, 0);
      },
    }),
    {
      name: 'cart-storage',
      version: 1,
      migrate: (saved) => migrateCart(saved) as CartStore,
    }
  )
);
