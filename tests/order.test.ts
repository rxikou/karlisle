import assert from 'node:assert/strict';
import { test } from 'node:test';
import { contactError } from '@/lib/contact';
import { draftOrder, type OrderDraft } from '@/lib/order';
import { placeOrder, type OrderStatus, type OrderStore } from '@/lib/placeOrder';
import { testPayment } from '@/lib/payment';

const contact = {
  email: 'maria@example.com',
  name: 'Maria Santos',
  address: '12 Sampaguita Street',
  city: 'Marikina',
  postal: '1801',
};
const order = (changes: object = {}) => ({
  key: '3f0c6a52-5c1b-4a53-9d38-0c6c5a1c2b11',
  contact,
  lines: [{ id: 'elemi', quantity: 2 }],
  gift: false,
  message: '',
  outcome: 'pay',
  ...changes,
});
const draft = (changes?: object) => {
  const result = draftOrder(order(changes));
  assert.ok(result.success, result.success ? '' : result.error);
  return result.draft;
};
const fails = (changes: object) => assert.equal(draftOrder(order(changes)).success, false);

/** Keeps orders in memory, one per key, like the database does. */
function memory() {
  const orders = new Map<string, { token: string; total: number; status: OrderStatus; draft: OrderDraft }>();
  const store: OrderStore = {
    async open(draft) {
      if (!orders.has(draft.key)) orders.set(draft.key, { token: `token-${orders.size + 1}`, total: draft.total, status: 'PENDING', draft });
      return { ...orders.get(draft.key)! };
    },
    async close(key, status) {
      const saved = orders.get(key)!;
      if (saved.status === 'PENDING') saved.status = status;
      return saved.status;
    },
  };
  return { orders, store };
}

test('totals the order in centavos from the shop’s own prices', () => {
  const { total, items } = draft({ lines: [{ id: 'elemi', quantity: 2 }, { id: 'sample-set', quantity: 1 }], gift: true });
  assert.equal(total, 2 * 5_900_00 + 1_450_00 + 250_00);
  assert.deepEqual(items[1], { productId: 'sample-set', name: 'Sample set', price: 1_450_00, quantity: 1 });
});

test('ignores a price, name, total or status sent by the browser', () => {
  const { total, items, ...rest } = draft({ total: 1, status: 'PAID', lines: [{ id: 'elemi', quantity: 1, price: 1, name: 'Free' }] });
  assert.equal(total, 5_900_00);
  assert.deepEqual(items, [{ productId: 'elemi', name: 'Elemi', price: 5_900_00, quantity: 1 }]);
  assert.ok(!('status' in rest));
});

for (const quantity of [-1, 0, 1.5, 11, NaN, Infinity, '2', null, undefined]) {
  test(`rejects a quantity of ${String(quantity)} (${typeof quantity})`, () => fails({ lines: [{ id: 'elemi', quantity }] }));
}

test('the limit counts the same product on several lines together', () => {
  fails({ lines: [{ id: 'elemi', quantity: 6 }, { id: 'elemi', quantity: 6 }] });
  assert.equal(draft({ lines: [{ id: 'elemi', quantity: 4 }, { id: 'elemi', quantity: 6 }] }).items.length, 1);
});

for (const [name, changes] of Object.entries({
  'a product we do not sell': { lines: [{ id: 'soir', quantity: 1 }] },
  'an empty bag': { lines: [] },
  'a blank name': { contact: { ...contact, name: '   ' } },
  'a bad email': { contact: { ...contact, email: 'maria@example' } },
  'a bad postal code': { contact: { ...contact, postal: '12' } },
  'no contact': { contact: undefined },
  'a message that is too long': { gift: true, message: 'a'.repeat(121) },
  'a key that is not ours': { key: 'x' },
  'an unknown payment result': { outcome: 'free' },
})) {
  test(`rejects ${name}`, () => fails(changes));
}

test('rejects something that is not an order at all', () => {
  for (const input of [undefined, null, 'x', 7, []]) assert.equal(draftOrder(input).success, false);
});

test('never passes on the name, email or address', () => {
  const saved = JSON.stringify(draft({ gift: true, message: 'Happy birthday' }));
  for (const value of Object.values(contact)) assert.ok(!saved.includes(value), value);
});

test('the message is one line, and only kept for a gift', () => {
  assert.equal(draft({ gift: true, message: ' Happy\n\nbirthday ' }).message, 'Happy birthday');
  assert.equal(draft({ gift: false, message: 'Happy birthday' }).message, '');
});

test('says what is wrong with a field, in words a visitor understands', () => {
  assert.equal(contactError('email', ''), 'Enter your email.');
  assert.match(contactError('email', 'maria')!, /incomplete/);
  assert.equal(contactError('postal', '12a4'), 'Enter the four numbers of your postal code.');
  for (const [field, value] of Object.entries(contact)) assert.equal(contactError(field as keyof typeof contact, value), undefined);
});

test('an order is paid only after the payment step', async () => {
  const { orders, store } = memory();
  const result = await placeOrder(draftOrder(order()), store, async ({ amount }) => {
    assert.equal([...orders.values()][0].status, 'PENDING');
    assert.equal(amount, 11_800_00);
    return 'paid';
  });
  assert.deepEqual(result, { status: 'paid', token: 'token-1' });
  assert.equal([...orders.values()][0].status, 'PAID');
});

test('pressing Pay twice makes one order, also at the same moment', async () => {
  const { orders, store } = memory();
  const pay = () => placeOrder(draftOrder(order()), store, testPayment('pay'));
  const results = [...(await Promise.all([pay(), pay()])), await pay()];
  assert.equal(orders.size, 1);
  for (const result of results) assert.deepEqual(result, { status: 'paid', token: 'token-1' });
});

test('a declined payment gives no link, and a paid order cannot become declined', async () => {
  const { orders, store } = memory();
  assert.deepEqual(await placeOrder(draftOrder(order()), store, testPayment('decline')), { status: 'declined' });
  const key = '9b2d7a10-4a0e-4b0f-8f5e-6f0f5f6a7c22';
  await placeOrder(draftOrder(order({ key })), store, testPayment('pay'));
  assert.equal((await placeOrder(draftOrder(order({ key })), store, testPayment('decline'))).status, 'paid');
  assert.deepEqual([...orders.values()].map((saved) => saved.status), ['DECLINED', 'PAID']);
});

test('bad input is never saved or charged', async () => {
  const { orders, store } = memory();
  const result = await placeOrder(draftOrder(order({ lines: [] })), store, async () => assert.fail('charged'));
  assert.deepEqual(result, { status: 'error', error: 'Your bag is empty.' });
  assert.equal(orders.size, 0);
});
