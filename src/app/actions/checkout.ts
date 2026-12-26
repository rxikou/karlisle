"use server";

import { prisma } from '@/lib/prisma';
import { draftOrder, type OrderInput } from '@/lib/order';

export async function createOrderAction(input: OrderInput) {
  try {
    const result = await draftOrder(input, (ids) =>
      prisma.product.findMany({
        where: { id: { in: ids } },
        select: { id: true, price: true },
      })
    );

    if (!result.success) {
      return { success: false, error: result.error };
    }

    const { items, ...order } = result.order;
    const saved = await prisma.order.create({
      data: { ...order, orderItems: { create: items } },
      select: { id: true },
    });

    return { success: true, orderId: saved.id };
  } catch (error) {
    console.error('Error creating order:', error);
    return { success: false, error: 'Failed to process order. Please try again.' };
  }
}
