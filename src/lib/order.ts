import { z } from 'zod';
import { GIFT_PRICE, products, type ProductId } from '@/data/products';
import { contactSchema } from '@/lib/contact';
import { MAX_MESSAGE, MAX_QUANTITY } from '@/lib/limits';

const quantityMessage = `Quantity must be a whole number from 1 to ${MAX_QUANTITY}.`;
const emptyMessage = 'Your bag is empty.';

export const orderSchema = z.object({
  /** Made by the browser once per order, so pressing Pay twice makes one order. */
  key: z.uuid({ error: 'Please reload the page and try again.' }),
  contact: contactSchema,
  lines: z
    .array(
      z.object({
        id: z.string().min(1).max(64),
        quantity: z
          .number({ error: quantityMessage })
          .int(quantityMessage)
          .min(1, quantityMessage)
          .max(MAX_QUANTITY, quantityMessage),
      }),
      { error: emptyMessage }
    )
    .min(1, emptyMessage)
    .max(50, 'Your bag has too many lines.'),
  gift: z.boolean({ error: 'Choose whether this is a gift.' }),
  message: z
    .string({ error: 'The message on the card must be text.' })
    .transform((message) => message.replace(/\s+/g, ' ').trim())
    .pipe(z.string().max(MAX_MESSAGE, `The message on the card can have up to ${MAX_MESSAGE} characters.`)),
  /** The visitor chooses how the test payment ends. */
  outcome: z.enum(['pay', 'decline'], { error: 'Choose how the test payment ends.' }),
});

export type OrderInput = z.input<typeof orderSchema>;
export type Outcome = OrderInput['outcome'];

export interface OrderLine {
  productId: ProductId;
  name: string;
  /** Whole centavos for one. */
  price: number;
  quantity: number;
}

/** Everything that is saved. No name, email or address. */
export interface OrderDraft {
  key: string;
  total: number;
  gift: boolean;
  message: string;
  items: OrderLine[];
}

export type DraftResult =
  | { success: true; draft: OrderDraft; outcome: Outcome }
  | { success: false; error: string };

/** Turns untrusted input into an order that is safe to save. Names and prices always come from the shop, never from the browser. */
export function draftOrder(input: unknown): DraftResult {
  const parsed = orderSchema.safeParse(input);
  if (!parsed.success) return { success: false, error: parsed.error.issues[0].message };
  const { key, lines, gift, message, outcome } = parsed.data;

  // The same product can arrive on several lines, so the limit applies to the sum
  const quantities = new Map<string, number>();
  for (const { id, quantity } of lines) quantities.set(id, (quantities.get(id) ?? 0) + quantity);

  const items: OrderLine[] = [];
  for (const [id, quantity] of quantities) {
    const product = products.get(id as ProductId);
    if (!product) {
      return { success: false, error: 'Something in your bag is no longer available. Remove it and try again.' };
    }
    if (quantity > MAX_QUANTITY) {
      return { success: false, error: `You can order up to ${MAX_QUANTITY} of each product.` };
    }
    items.push({ productId: product.id, name: product.name, price: product.price, quantity });
  }

  const total = items.reduce((sum, item) => sum + item.price * item.quantity, gift ? GIFT_PRICE : 0);
  return { success: true, outcome, draft: { key, total, gift, message: gift ? message : '', items } };
}
