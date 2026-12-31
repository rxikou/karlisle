import assert from 'node:assert/strict';
import { test } from 'node:test';
import { allNotes, perfumes, slugs } from '@/data/perfumes';
import { products } from '@/data/products';
import { formatPrice } from '@/lib/money';

test('all six perfumes are there, in order, and can be bought', () => {
  assert.deepEqual(perfumes.map((perfume) => perfume.slug), [...slugs]);
  for (const slug of slugs) assert.ok(products.has(slug));
});

test('the notes in the short line are the notes on the perfume page', () => {
  for (const { summary, notes } of perfumes) {
    const inLine = summary.toLowerCase().split(', ').sort();
    assert.deepEqual(notes.map((note) => note.name.toLowerCase()).sort(), inLine);
  }
});

test('every note belongs to one perfume only', () => {
  assert.equal(new Set(allNotes.map((note) => note.name)).size, 18);
});

test('every note color can be read on paper', () => {
  const luminance = (hex: string) => {
    const [r, g, b] = [1, 3, 5]
      .map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
      .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  for (const { name, color } of allNotes) {
    const contrast = (luminance('#f3f1ec') + 0.05) / (luminance(color) + 0.05);
    assert.ok(contrast >= 4.5, `${name} has only ${contrast.toFixed(2)} to 1`);
  }
});

test('prices show pesos without decimals', () => {
  assert.equal(formatPrice(5_900_00), '₱5,900');
  assert.equal(formatPrice(250_00), '₱250');
});
