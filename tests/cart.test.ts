import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { migrateCart, useCartStore } from '@/store/cartStore';

const item = (size: string, price: number) => ({ id: 'elemi', name: 'Élémi', price, imageUrl: '', size });
const cart = () => useCartStore.getState();

beforeEach(() => cart().clearCart());

test('keeps two sizes of one perfume on separate lines', () => {
  cart().addItem(item('50 ml', 5900));
  cart().addItem(item('10 ml', 1450));
  cart().addItem(item('50 ml', 5900));
  assert.deepEqual(cart().items.map((i) => [i.size, i.quantity]), [['50 ml', 2], ['10 ml', 1]]);
  assert.equal(cart().getTotal(), 13250);
});

test('changes and removes only the chosen size', () => {
  cart().addItem(item('50 ml', 5900));
  cart().addItem(item('10 ml', 1450));
  cart().updateQuantity('elemi', 3, '10 ml');
  cart().removeItem('elemi', '50 ml');
  assert.deepEqual(cart().items.map((i) => [i.size, i.quantity]), [['10 ml', 3]]);
});

test('keeps every quantity between 1 and 10', () => {
  cart().addItem(item('50 ml', 5900), 8);
  cart().addItem(item('50 ml', 5900), 8);
  assert.equal(cart().getItemCount(), 10);
  cart().updateQuantity('elemi', -5, '50 ml');
  assert.equal(cart().getItemCount(), 1);
});

test('drops wrongly priced free vials from bags saved earlier', () => {
  const saved = { items: [{ ...item('2ml Discovery Vial', 5900), quantity: 1 }, { ...item('50 ml', 5900), quantity: 40 }] };
  assert.deepEqual(migrateCart(saved).items.map((i) => [i.size, i.quantity]), [['50 ml', 10]]);
  assert.deepEqual(migrateCart(null), { items: [] });
});
