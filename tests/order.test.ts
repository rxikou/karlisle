import assert from 'node:assert/strict';
import { test } from 'node:test';
import { draftOrder } from '@/lib/order';

const catalogue = [
  { id: 'elemi', price: 5900 },
  { id: 'encre', price: 1450 },
];
const findProducts = async (ids: string[]) => catalogue.filter((p) => ids.includes(p.id));

const order = (changes: object = {}) => ({
  customerName: 'Test Person',
  customerEmail: 'test@example.com',
  shippingAddress: '1 Sample Street',
  city: 'Manila',
  postalCode: '1000',
  items: [{ productId: 'elemi', quantity: 2 }],
  ...changes,
});
const withQuantity = (quantity: unknown) => order({ items: [{ productId: 'elemi', quantity }] });

test('totals the order from catalogue prices and leaves it unpaid', async () => {
  const result = await draftOrder(
    order({ items: [{ productId: 'elemi', quantity: 2 }, { productId: 'encre', quantity: 1 }] }),
    findProducts
  );
  assert.ok(result.success);
  assert.equal(result.order.totalAmount, 13250);
  assert.equal(result.order.status, 'PENDING_PAYMENT');
});

test('ignores a price or status sent by the browser', async () => {
  const result = await draftOrder(
    order({ status: 'PAID', totalAmount: 1, items: [{ productId: 'elemi', quantity: 1, price: 1 }] }),
    findProducts
  );
  assert.ok(result.success);
  assert.equal(result.order.totalAmount, 5900);
  assert.equal(result.order.items[0].price, 5900);
  assert.equal(result.order.status, 'PENDING_PAYMENT');
});

for (const quantity of [-1, 0, 1.5, 11, NaN, Infinity, '2', null, undefined]) {
  test(`rejects a quantity of ${String(quantity)} (${typeof quantity})`, async () => {
    const result = await draftOrder(withQuantity(quantity), findProducts);
    assert.equal(result.success, false);
  });
}

test('applies the limit across repeated lines', async () => {
  const items = [{ productId: 'elemi', quantity: 6 }, { productId: 'elemi', quantity: 6 }];
  assert.equal((await draftOrder(order({ items }), findProducts)).success, false);
});

test('rejects a perfume that is not in the catalogue', async () => {
  const items = [{ productId: 'elemi', quantity: 1 }, { productId: 'missing', quantity: 1 }];
  assert.equal((await draftOrder(order({ items }), findProducts)).success, false);
});

for (const [name, input] of Object.entries({
  'an empty bag': order({ items: [] }),
  'a blank name': order({ customerName: '   ' }),
  'a bad email': order({ customerEmail: 'not-an-email' }),
  'a bad postal code': order({ postalCode: '12' }),
  'a missing payload': undefined,
})) {
  test(`rejects ${name} before reading the catalogue`, async () => {
    const result = await draftOrder(input, async () => assert.fail('catalogue was read'));
    assert.equal(result.success, false);
  });
}
