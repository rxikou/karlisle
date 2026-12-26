import Link from 'next/link';

export default function Footer() {
  return (
    <footer className="luxury-footer">
      <div className="footer-container">
        <div className="footer-col brand-col">
          <h3>FRANÇOIS GRÉGOIRE</h3>
          <p className="footer-desc">
            Purveyor of niche and haute French perfumery. Bringing timeless olfactory artistry directly to the Philippine market.
          </p>
          <p className="footer-location">
            Flagship Atelier: Bonifacio Global City, Taguig &bull; Paris 8e
          </p>
        </div>

        <div className="footer-col">
          <h4>THE HOUSES</h4>
          <ul>
            <li><Link href="/catalog/jean-paul-gaultier">Jean Paul Gaultier</Link></li>
            <li><Link href="/catalog/maison-margiela">Maison Margiela</Link></li>
            <li><Link href="/catalog/maison-francis-kurkdjian">Maison Francis Kurkdjian</Link></li>
            <li><Link href="/catalog">All Fragrances</Link></li>
          </ul>
        </div>

        <div className="footer-col">
          <h4>CLIENT SERVICE</h4>
          <ul>
            <li><Link href="/cart">My Shopping Bag</Link></li>
            <li><Link href="/checkout">Express Checkout</Link></li>
            <li><span>Authenticity Guarantee</span></li>
            <li><span>Complimentary 2ml Samples</span></li>
          </ul>
        </div>

        <div className="footer-col">
          <h4>NEWSLETTER & VIP</h4>
          <p className="newsletter-perk">
            Receive early access to limited release batches and private fragrance previews.
          </p>
          <div className="footer-secure-tag">
            <span>🔒 SSL Secured &bull; Neon Cloud Database</span>
          </div>
        </div>
      </div>

      <div className="footer-bottom">
        <p>&copy; {new Date().getFullYear()} François Grégoire Haute Parfumerie. All rights reserved.</p>
        <p className="footer-tech-tag">Built with Next.js 16, React 19, TypeScript &amp; Neon PostgreSQL</p>
      </div>
    </footer>
  );
}
