import type { Outcome } from '@/lib/order';

export interface Charge {
  /** The same key never charges twice. */
  key: string;
  /** Whole centavos. */
  amount: number;
}

/** What checkout needs from a payment provider. A real one, such as PayMongo, can take the place of the test payment. */
export type TakePayment = (charge: Charge) => Promise<'paid' | 'declined'>;

/** The test payment: no card and no money. The visitor chooses how it ends. */
export const testPayment =
  (outcome: Outcome): TakePayment =>
  async () =>
    outcome === 'pay' ? 'paid' : 'declined';
