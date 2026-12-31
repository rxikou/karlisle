import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { bagTotal, cleanBag, countItems, useBag } from '@/store/bagStore';

const bag = () => useBag.getState();

beforeEach(() => useBag.setState({ lines: [], gift: false }));

test('adds one line per product and totals it in centavos', () => {
  bag().add('elemi');
  bag().add('sample-set');
  bag().add('elemi');
  assert.deepEqual(bag().lines, [{ id: 'elemi', quantity: 2 }, { id: 'sample-set', quantity: 1 }]);
  assert.equal(countItems(bag().lines), 3);
  assert.equal(bagTotal(bag().lines, false), 13_250_00);
});

test('never goes above 10 of one product', () => {
  for (let i = 0; i < 14; i++) bag().add('ilocos');
  assert.deepEqual(bag().lines, [{ id: 'ilocos', quantity: 10 }]);
  bag().setQuantity('ilocos', 99);
  assert.equal(countItems(bag().lines), 10);
});

test('a quantity below 1 removes only that line', () => {
  bag().add('ilocos');
  bag().add('saresa');
  bag().setQuantity('ilocos', 0);
  assert.deepEqual(bag().lines, [{ id: 'saresa', quantity: 1 }]);
});

test('gift wrapping is one price for the order, and nothing for an empty bag', () => {
  assert.equal(bagTotal([], true), 0);
  assert.equal(bagTotal([{ id: 'elemi', quantity: 2 }], true), 12_050_00);
});

test('a saved bag keeps only real products and possible quantities', () => {
  const saved = {
    gift: 'yes',
    lines: [
      { id: 'elemi', quantity: 40, price: 1 },
      { id: 'soir', quantity: 1 },
      { id: 'saresa', quantity: -2 },
      { id: 'dalayap', quantity: 'many' },
      { id: 'ilocos', quantity: 2.7 },
      null,
    ],
  };
  assert.deepEqual(cleanBag(saved), {
    lines: [{ id: 'elemi', quantity: 10 }, { id: 'ilocos', quantity: 2 }],
    gift: false,
  });
  for (const broken of [null, undefined, 'x', { lines: 'x' }]) assert.deepEqual(cleanBag(broken), { lines: [], gift: false });
});
