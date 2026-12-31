import { perfumes, type Slug } from '@/data/perfumes';

/** Everything that can go in the bag. Prices are whole centavos, so totals never pick up rounding errors. */

export type ProductId = Slug | 'sample-set';

export interface Product {
  id: ProductId;
  name: string;
  price: number;
}

export const GIFT_PRICE = 250_00;

export const products = new Map<ProductId, Product>([
  ...perfumes.map(({ slug, name }): [ProductId, Product] => [slug, { id: slug, name, price: 5_900_00 }]),
  ['sample-set', { id: 'sample-set', name: 'Sample set', price: 1_450_00 }],
]);

export const getProduct = (id: ProductId) => products.get(id)!;
