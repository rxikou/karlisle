import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { test } from 'node:test';
import { pages } from '@/components/links';

const home = readdirSync('src/components/home')
  .filter((file) => file.endsWith('.tsx'))
  .map((file) => readFileSync(`src/components/home/${file}`, 'utf8'))
  .join();

test('every link in the menu and the footer leads to a page, or to a part of the home page', () => {
  for (const { href, name } of pages) {
    const [page, part] = href.split('#');
    assert.ok(existsSync(`src/app${page}/page.tsx`), `${name}: no page at ${page}`);
    if (part) assert.ok(page === '/' && home.includes(`id="${part}"`), `${name}: no part called ${part}`);
  }
});
