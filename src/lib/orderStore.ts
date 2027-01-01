import { randomBytes } from 'node:crypto';
import { Prisma } from '@prisma/client';
import type { OrderStore } from '@/lib/placeOrder';
import { prisma } from '@/lib/prisma';

const saved = { token: true, total: true, status: true } as const;
const KEY_TAKEN = 'P2002';

export const orderStore: OrderStore = {
  async open({ key, items, ...order }) {
    try {
      return await prisma.shopOrder.create({
        data: { ...order, key, token: randomBytes(24).toString('base64url'), items: { create: items } },
        select: saved,
      });
    } catch (error) {
      if (!(error instanceof Prisma.PrismaClientKnownRequestError) || error.code !== KEY_TAKEN) throw error;
      return prisma.shopOrder.findUniqueOrThrow({ where: { key }, select: saved });
    }
  },
  async close(key, status) {
    await prisma.shopOrder.updateMany({ where: { key, status: 'PENDING' }, data: { status } });
    return (await prisma.shopOrder.findUniqueOrThrow({ where: { key }, select: saved })).status;
  },
};

const TOKEN = /^[\w-]{32}$/;

/** A paid order, found by the private part of its link. */
export async function findOrder(token: string) {
  if (!TOKEN.test(token)) return null;
  return prisma.shopOrder.findFirst({
    where: { token, status: 'PAID' },
    select: {
      id: true,
      total: true,
      gift: true,
      message: true,
      items: { select: { productId: true, name: true, price: true, quantity: true }, orderBy: { id: 'asc' } },
    },
  });
}
