import { notFound } from 'next/navigation';
import Link from 'next/link';
import { prisma } from '@/lib/prisma';
import { formatPrice } from '@/lib/utils';
import ProductActions from '@/components/ProductActions';
import ProductCard from '@/components/ProductCard';

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const product = await prisma.product.findUnique({
    where: { slug },
  });

  if (!product) {
    return { title: 'Fragrance Not Found | François Grégoire' };
  }

  return {
    title: `${product.name} | ${product.brand} | François Grégoire`,
    description: product.description || `Discover ${product.name} by ${product.brand} at François Grégoire.`,
  };
}

export default async function ProductDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const product = await prisma.product.findUnique({
    where: { slug },
  });

  if (!product) {
    notFound();
  }

  // Fetch related fragrances from the same house
  const relatedProducts = await prisma.product.findMany({
    where: {
      brandSlug: product.brandSlug,
      id: { not: product.id },
    },
    take: 3,
  });

  return (
    <main className="pdp-main">
      {/* Breadcrumb Navigation */}
      <nav className="pdp-breadcrumbs" aria-label="Breadcrumb">
        <Link href="/">HOME</Link>
        <span className="separator">/</span>
        <Link href="/catalog">CATALOG</Link>
        <span className="separator">/</span>
        <Link href={`/catalog/${product.brandSlug}`}>{product.brand.toUpperCase()}</Link>
        <span className="separator">/</span>
        <span className="current">{product.name.toUpperCase()}</span>
      </nav>

      <div className="pdp-grid">
        {/* Left Column: Visual Presentation */}
        <div className="pdp-gallery-column">
          <div className="pdp-image-container">
            <span className="pdp-brand-tag">{product.brand}</span>
            <img 
              src={product.imageUrl} 
              alt={product.name} 
              className="pdp-hero-image"
            />
          </div>
          <div className="pdp-authenticity-badge">
            <p className="badge-text">100% Genuine Perfumery &bull; Direct Import &bull; Batch Coded</p>
          </div>
        </div>

        {/* Right Column: Scent Details & Commerce Actions */}
        <div className="pdp-details-column">
          {product.collection && (
            <p className="pdp-collection-label">{product.collection}</p>
          )}
          <h1 className="pdp-title">{product.name}</h1>
          <p className="pdp-brand-name">{product.brand}</p>
          
          <div className="pdp-price-wrap">
            <span className="pdp-price">{formatPrice(product.price)}</span>
            <span className="pdp-tax-note">Tax Included &bull; Complimentary Shipping</span>
          </div>

          <div className="pdp-description-block">
            <p>{product.description}</p>
          </div>

          {/* Scent Pyramid (High Value Visual for Fragrance Enthusiasts) */}
          <div className="scent-pyramid-container">
            <h3 className="pyramid-heading">OLFACTORY PYRAMID & NOTES</h3>
            
            <div className="notes-grid">
              {product.topNotes && (
                <div className="note-card">
                  <div className="note-badge top-note">TOP NOTES</div>
                  <p className="note-content">{product.topNotes}</p>
                  <span className="note-hint">First 15 minutes of impression</span>
                </div>
              )}
              {product.heartNotes && (
                <div className="note-card">
                  <div className="note-badge heart-note">HEART NOTES</div>
                  <p className="note-content">{product.heartNotes}</p>
                  <span className="note-hint">The soul of the fragrance (2-4 hrs)</span>
                </div>
              )}
              {product.baseNotes && (
                <div className="note-card">
                  <div className="note-badge base-note">BASE NOTES</div>
                  <p className="note-content">{product.baseNotes}</p>
                  <span className="note-hint">The lingering trail (6-12+ hrs)</span>
                </div>
              )}
            </div>
          </div>

          {/* Interactive Commerce Actions (Add to Bag, Size Selector) */}
          <ProductActions product={product} />

          {/* Service Promises */}
          <div className="pdp-perks-list">
            <div className="pdp-perk">
              <span className="icon">🚚</span>
              <div>
                <strong>Express Delivery Across the Philippines</strong>
                <p>Delivered securely in temperature-controlled packaging within 2-4 days.</p>
              </div>
            </div>
            <div className="pdp-perk">
              <span className="icon">🎁</span>
              <div>
                <strong>Complimentary Luxury Presentation</strong>
                <p>Shipped in François Grégoire signature debossed black box with ribbon.</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Related Products from the Same House */}
      {relatedProducts.length > 0 && (
        <section className="pdp-related-section">
          <div className="related-header">
            <h2>MORE FROM {product.brand.toUpperCase()}</h2>
            <Link href={`/catalog/${product.brandSlug}`} className="view-house-link">
              View All {product.brand} &rarr;
            </Link>
          </div>
          <div className="product-container">
            {relatedProducts.map((p) => (
              <ProductCard
                key={p.id}
                id={p.id}
                slug={p.slug}
                name={p.name}
                brand={p.brand}
                price={p.price}
                imageUrl={p.imageUrl}
                size={p.size || undefined}
              />
            ))}
          </div>
        </section>
      )}
    </main>
  );
}
