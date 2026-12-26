import Link from 'next/link';
import { connection } from 'next/server';
import { prisma } from '@/lib/prisma';
import ProductCard from '@/components/ProductCard';

export const metadata = {
  title: 'François Grégoire | Haute Parfumerie & Niche Fragrances',
  description: 'Curated French niche fragrances from iconic perfume houses delivered across the Philippines.',
};

export default async function Home() {
  // Read products per visit: prices stay current and builds never need the database.
  await connection();

  const featuredProducts = await prisma.product.findMany({
    where: { featured: true },
    take: 4,
    orderBy: { price: 'desc' },
  });

  return (
    <>
      <div id="Banner-Photo">
        <video autoPlay muted loop id="banner-video">
          <source src="/assets/video/paris-video.mp4" type="video/mp4" />
          Your browser does not support the video tag.
        </video>
        <p>WELCOME TO FRANÇOIS GRÉGOIRE</p>
      </div>
      
      <div id="brands-banner">
        <p>THE HOUSES</p>
      </div>

      <div id="perfumebrands-container">
        <div className="brand">
          <img 
            src="https://media.theperfumeshop.com/medias/sys_master/prd-images/hd4/h72/9131928354846/prd-extra1-1295028_420x420/jean-paul-gaultier-la-belle-paradise-garden-eau-de-parfum-spray-420x420.jpg" 
            alt="Jean Paul Gaultier" 
          />
          <div className="brand-overlay">
            <h2>Jean Paul Gaultier</h2>
            <Link href="/catalog/jean-paul-gaultier">
              <button className="discover-button">DISCOVER</button>
            </Link>
          </div>
        </div>

        <div className="brand">
          <img 
            src="https://beaumag.pl/wp-content/uploads/2024/07/maison-margiela-replica-afternoon-delight-perfumy-2024.jpg" 
            alt="Maison Margiela" 
          />
          <div className="brand-overlay">
            <h2>Maison Margiela</h2>
            <Link href="/catalog/maison-margiela">
              <button className="discover-button">DISCOVER</button>
            </Link>
          </div>
        </div>

        <div className="brand">
          <img 
            src="https://assets.vogue.com/photos/62baf1f21a0aae9ac9699b7c/master/pass/MFK-BR540-2022-70ml-duo-1080x1080-nologo.jpg" 
            alt="Maison Francis Kurkdjian" 
          />
          <div className="brand-overlay">
            <h2>Maison Francis Kurkdjian</h2>
            <Link href="/catalog/maison-francis-kurkdjian">
              <button className="discover-button">DISCOVER</button>
            </Link>
          </div>
        </div>
      </div>

      {/* Featured Products from Neon PostgreSQL */}
      {featuredProducts.length > 0 && (
        <section className="homepage-featured-section">
          <div className="featured-banner-header">
            <h2>CURATED MASTERPIECES</h2>
            <p>Signature creations chosen for exceptional longevity and character</p>
          </div>
          <div className="product-container">
            {featuredProducts.map((p) => (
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
          <div className="view-all-cta">
            <Link href="/catalog" className="browse-catalog-btn">
              VIEW FULL CATALOG &rarr;
            </Link>
          </div>
        </section>
      )}
      
      <div id="about-us">
        <h2 className="about-title">Niche Within Your Reach</h2>
        <p className="about-description">
          At François Grégoire, we believe that luxury should be accessible to discerning collectors. As an online boutique, we specialize in bringing authentic niche creations from iconic perfume houses — including Jean Paul Gaultier, Maison Margiela, and Maison Francis Kurkdjian — to the Philippine market.
        </p>
        <p className="about-description">
          Our mission is to offer premium scents with guaranteed batch authenticity and temperature-controlled storage, ensuring that the allure of high-end perfumery is within reach.
        </p>
      </div>
      
      <div id="about-info">
        <div className="about-content">
          <div className="info-container">
            <div className="image-section">
              <img 
                src="https://www.franciskurkdjian.com/on/demandware.static/-/Library-Sites-MaisonFrancisKurkdjianSharedLibrary/default/dw43f01a44/FragranceFinder/Fragrance-Finder_diptyque_desktop_2096x1458.jpg" 
                alt="A curated collection of niche fragrances by François Grégoire" 
              />
            </div>
            <section className="text-section" aria-label="Information about François Grégoire">
              <h1>World Class Perfumers</h1>
              <p>Well known artistry and expertise showcased at the highest level. Experience the elegance and sophistication of niche perfumes that elevate your personal style and express your individuality.</p>
            </section>
          </div>

          <div className="info-container">
            <div className="image-section">
              <img 
                src="https://www.franciskurkdjian.com/on/demandware.static/-/Library-Sites-MaisonFrancisKurkdjianSharedLibrary/default/dw1364fb82/Engraving/2024/PMGS2024_Diptych-engraving_visuel-secondaire_01_DUO_2096x1458.gif" 
                alt="Artisan fragrance craftsmanship" 
              />
            </div>
            <section className="text-section" aria-label="Information about François Grégoire">
              <h1>Capturing Fleeting Moments</h1>
              <p>Experience the essence of cherished memories with every fragrance. Each bottle encapsulates the beauty of fleeting moments, allowing you to smell the sunrise and feel the warmth of a new day.</p>
            </section>
          </div>
        </div>

        <div id="shop-now-button">
          <Link href="/catalog" className="shop-now-btn" aria-label="Shop Now">
            <span>EXPLORE THE COLLECTION</span>
          </Link>
        </div>
      </div>
    </>
  );
}
