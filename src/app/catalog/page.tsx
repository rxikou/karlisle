import Link from 'next/link';
import { prisma } from '@/lib/prisma';
import ProductCard from '@/components/ProductCard';

export const metadata = {
  title: 'Full Fragrance Catalog | François Grégoire',
  description: 'Explore the complete collection of luxury niche perfumes from iconic French perfumery houses.',
};

export default async function CatalogPage({
  searchParams,
}: {
  searchParams: Promise<{ house?: string }>;
}) {
  const { house } = await searchParams;

  const whereClause = house ? { brandSlug: house } : {};

  const products = await prisma.product.findMany({
    where: whereClause,
    orderBy: { price: 'asc' },
  });

  const houses = [
    { label: 'ALL HOUSES', slug: '' },
    { label: 'JEAN PAUL GAULTIER', slug: 'jean-paul-gaultier' },
    { label: 'MAISON MARGIELA', slug: 'maison-margiela' },
    { label: 'MAISON FRANCIS KURKDJIAN', slug: 'maison-francis-kurkdjian' },
  ];

  return (
    <main className="catalog-index-page">
      <div className="catalog-hero-banner">
        <h1 className="catalog-hero-title">HAUTE PARFUMERIE CATALOG</h1>
        <p className="catalog-hero-subtitle">
          Curated collection of mastercrafted olfactory compositions from iconic French perfume houses.
        </p>
      </div>

      {/* House Filter Tabs */}
      <div className="catalog-filter-bar">
        <div className="filter-tabs">
          {houses.map((h) => {
            const isActive = (house || '') === h.slug;
            const href = h.slug ? `/catalog?house=${h.slug}` : '/catalog';
            return (
              <Link
                key={h.label}
                href={href}
                className={`filter-tab ${isActive ? 'active' : ''}`}
              >
                {h.label}
              </Link>
            );
          })}
        </div>
        <p className="product-count-label">{products.length} Fragrance{products.length === 1 ? '' : 's'}</p>
      </div>

      {/* Products Grid */}
      <div className="product-container">
        {products.map((product) => (
          <ProductCard
            key={product.id}
            id={product.id}
            slug={product.slug}
            name={product.name}
            brand={product.brand}
            price={product.price}
            imageUrl={product.imageUrl}
            size={product.size || undefined}
          />
        ))}
      </div>
    </main>
  );
}
