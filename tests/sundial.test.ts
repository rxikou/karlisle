import assert from 'node:assert/strict';
import { existsSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import { filmHours, frameUrl, hours } from '@/data/hours';
import { slugs } from '@/data/perfumes';
import { clock, frameAt, hourAt, untilBest } from '@/lib/dial';

test('hours are written the way people say them', () => {
  const said = { 0: '12:00 AM', 5.5: '5:30 AM', 12: '12:00 PM', 17.5: '5:30 PM', 23.999: '12:00 AM', 26.25: '2:15 AM' };
  for (const [hour, words] of Object.entries(said)) assert.equal(clock(Number(hour)), words);
});

test('scrolling only ever moves the sun forward, and it waits at the best hour', () => {
  for (const slug of slugs) {
    const day = hours[slug];
    let before = day.from;
    for (let p = 0; p <= 1.0001; p += 0.005) {
      const hour = hourAt(p, day);
      assert.ok(hour >= before - 1e-9, `${slug} goes back at ${p}`);
      before = hour;
    }
    assert.equal(hourAt(0, day), day.from);
    assert.equal(hourAt(1, day), day.to);
    for (const p of [0.34, 0.42, 0.5]) assert.equal(hourAt(p, day), day.best);
  }
});

test('every film covers its hours, has one frame at the best hour, and all its pictures', () => {
  for (const slug of slugs) {
    const { from, best, to } = hours[slug];
    const list = filmHours(slug);
    assert.deepEqual([list[0], list.at(-1)], [from, to]);
    assert.ok(list.every((hour, i) => !i || hour - list[i - 1] === 1 / 8), slug);
    assert.equal(frameAt(best, list) % 2, 0, `${slug}: phones get every second frame and need this one too`);
    list.forEach((_, i) => assert.ok(existsSync(`public${frameUrl(slug, i)}`), frameUrl(slug, i)));
    assert.equal(readdirSync(`public/film/${slug}`).length, list.length);
  }
});

test('an hour between two frames falls between them', () => {
  assert.equal(frameAt(9.5, [8, 9, 10]), 1.5);
  assert.equal(frameAt(7, [8, 9, 10]), 0);
  assert.equal(frameAt(11, [8, 9, 10]), 2);
});

test('compares the visitor’s clock with the perfume’s hour, also past midnight', () => {
  assert.equal(untilBest(17.5, 17.5), 'It is 5:30 PM where you are. This is its moment.');
  assert.match(untilBest(18, 17.5), /This is its moment/);
  assert.match(untilBest(16.4, 17.5), /about an hour away/);
  assert.match(untilBest(23, 5.5), /in 7 hours/);
});
