'use server';

import { draftOrder, type OrderInput } from '@/lib/order';
import { orderStore } from '@/lib/orderStore';
import { testPayment } from '@/lib/payment';
import { placeOrder, type PlaceResult } from '@/lib/placeOrder';

export async function payAction(input: OrderInput): Promise<PlaceResult> {
  try {
    const drafted = draftOrder(input);
    return await placeOrder(drafted, orderStore, testPayment(drafted.success ? drafted.outcome : 'decline'));
  } catch (error) {
    console.error('Order failed:', error);
    return { status: 'error', error: 'We could not finish your order. Please try again. It will not be placed twice.' };
  }
}
