"use server";

import { prisma } from '@/lib/prisma';

export interface CheckoutItemPayload {
  productId: string;
  quantity: number;
  price: number;
}

export interface CheckoutFormPayload {
  customerName: string;
  customerEmail: string;
  shippingAddress: string;
  city: string;
  postalCode: string;
  items: CheckoutItemPayload[];
}

export async function createOrderAction(payload: CheckoutFormPayload) {
  try {
    if (!payload.items || payload.items.length === 0) {
      return { success: false, error: 'Your cart is empty.' };
    }

    if (!payload.customerName || !payload.customerEmail || !payload.shippingAddress) {
      return { success: false, error: 'Please provide all required shipping information.' };
    }

    // Verify products and compute total
    let totalAmount = 0;
    const orderItemsData = [];

    for (const item of payload.items) {
      const product = await prisma.product.findUnique({
        where: { id: item.productId },
      });

      if (!product) {
        return { success: false, error: `Product not found: ${item.productId}` };
      }

      const itemTotal = product.price * item.quantity;
      totalAmount += itemTotal;

      orderItemsData.push({
        productId: product.id,
        quantity: item.quantity,
        price: product.price,
      });
    }

    // Create Order with nested OrderItems in Neon PostgreSQL
    const order = await prisma.order.create({
      data: {
        customerName: payload.customerName,
        customerEmail: payload.customerEmail,
        shippingAddress: payload.shippingAddress,
        city: payload.city,
        postalCode: payload.postalCode,
        totalAmount,
        status: 'CONFIRMED',
        orderItems: {
          create: orderItemsData,
        },
      },
    });

    return { success: true, orderId: order.id };
  } catch (error) {
    console.error('Error creating order:', error);
    return { success: false, error: 'Failed to process order. Please try again.' };
  }
}
