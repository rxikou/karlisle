import type { OrderDraft, DraftResult } from '@/lib/order';
import type { TakePayment } from '@/lib/payment';

export type OrderStatus = 'PENDING' | 'PAID' | 'DECLINED';

export interface SavedOrder {
  token: string;
  total: number;
  status: OrderStatus;
}

/** Where orders are kept. */
export interface OrderStore {
  /** Saves the order as PENDING, or returns the one that already has this key. */
  open: (draft: OrderDraft) => Promise<SavedOrder>;
  /** Ends a PENDING order, and returns how it ended. An order that has already ended stays as it is. */
  close: (key: string, status: 'PAID' | 'DECLINED') => Promise<OrderStatus>;
}

export type PlaceResult =
  | { status: 'paid'; token: string }
  | { status: 'declined' }
  | { status: 'error'; error: string };

/** Saves the order, takes the payment and only then marks it as paid. Calling it again with the same key never makes a second order. */
export async function placeOrder(
  drafted: DraftResult,
  store: OrderStore,
  pay: TakePayment
): Promise<PlaceResult> {
  if (!drafted.success) return { status: 'error', error: drafted.error };
  const { draft } = drafted;

  const order = await store.open(draft);
  let { status } = order;
  if (status === 'PENDING') {
    const result = await pay({ key: draft.key, amount: order.total });
    status = await store.close(draft.key, result === 'paid' ? 'PAID' : 'DECLINED');
  }
  return status === 'PAID' ? { status: 'paid', token: order.token } : { status: 'declined' };
}
