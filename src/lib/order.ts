import { z } from 'zod';
import { MAX_QUANTITY } from '@/lib/limits';

const MAX_LINES = 50;

const text = (label: string, max: number) =>
  z
    .string({ error: `${label} is required.` })
    .trim()
    .min(1, `${label} is required.`)
    .max(max, `${label} is too long.`);

const quantityMessage = `Quantity must be a whole number from 1 to ${MAX_QUANTITY}.`;

export const orderSchema = z.object({
  customerName: text('Full name', 120),
  customerEmail: z
    .string({ error: 'Email is required.' })
    .trim()
    .max(254, 'Email is too long.')
    .pipe(z.email('Enter a valid email address.')),
  shippingAddress: text('Delivery address', 300),
  city: text('City', 120),
  postalCode: z
    .string({ error: 'Postal code is required.' })
    .trim()
    .regex(/^\d{4}$/, 'Postal code must be four digits.'),
  items: z
    .array(
      z.object({
        productId: z.string().min(1).max(64),
        quantity: z
          .number({ error: quantityMessage })
          .int(quantityMessage)
          .min(1, quantityMessage)
          .max(MAX_QUANTITY, quantityMessage),
      }),
      { error: 'Your cart is empty.' }
    )
    .min(1, 'Your cart is empty.')
    .max(MAX_LINES, 'Your cart has too many lines.'),
});

export type OrderInput = z.input<typeof orderSchema>;

export type OrderDraft = Omit<z.output<typeof orderSchema>, 'items'> & {
  totalAmount: number;
  status: 'PENDING_PAYMENT';
  items: { productId: string; quantity: number; price: number }[];
};

export type OrderResult =
  | { success: true; order: OrderDraft }
  | { success: false; error: string };

type FindProducts = (ids: string[]) => Promise<{ id: string; price: number }[]>;

/**
 * Turns untrusted checkout input into an order that is safe to save.
 * Prices always come from the catalogue, never from the browser.
 */
export async function draftOrder(input: unknown, findProducts: FindProducts): Promise<OrderResult> {
  const parsed = orderSchema.safeParse(input);
  if (!parsed.success) {
    return { success: false, error: parsed.error.issues[0].message };
  }

  const { items, ...customer } = parsed.data;

  // The same perfume can arrive on several lines, so the limit applies to the sum.
  const quantities = new Map<string, number>();
  for (const { productId, quantity } of items) {
    quantities.set(productId, (quantities.get(productId) ?? 0) + quantity);
  }
  if ([...quantities.values()].some((quantity) => quantity > MAX_QUANTITY)) {
    return { success: false, error: `You can order up to ${MAX_QUANTITY} of each perfume.` };
  }

  const products = await findProducts([...quantities.keys()]);
  const prices = new Map(products.map((product) => [product.id, product.price]));

  const lines: OrderDraft['items'] = [];
  for (const [productId, quantity] of quantities) {
    const price = prices.get(productId);
    if (price === undefined) {
      return { success: false, error: 'A perfume in your bag is no longer available. Remove it and try again.' };
    }
    lines.push({ productId, quantity, price });
  }

  return {
    success: true,
    order: {
      ...customer,
      status: 'PENDING_PAYMENT',
      totalAmount: lines.reduce((total, line) => total + line.price * line.quantity, 0),
      items: lines,
    },
  };
}
