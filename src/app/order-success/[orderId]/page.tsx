import { notFound } from 'next/navigation';
import Link from 'next/link';
import { prisma } from '@/lib/prisma';
import { formatPrice } from '@/lib/utils';

export const metadata = {
  title: 'Order Received | François Grégoire',
  description: 'Thank you for your order with François Grégoire Haute Parfumerie.',
  robots: { index: false, follow: false },
};

export default async function OrderSuccessPage({
  params,
}: {
  params: Promise<{ orderId: string }>;
}) {
  const { orderId } = await params;

  const order = await prisma.order.findUnique({
    where: { id: orderId },
    // Anyone with the link can open this page, so personal details are never loaded.
    select: {
      id: true,
      createdAt: true,
      totalAmount: true,
      orderItems: {
        select: {
          id: true,
          quantity: true,
          price: true,
          product: { select: { name: true, brand: true, size: true, imageUrl: true } },
        },
      },
    },
  });

  if (!order) {
    notFound();
  }

  const shortId = order.id.slice(0, 8).toUpperCase();
  const orderDate = new Intl.DateTimeFormat('en-PH', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(order.createdAt);

  return (
    <main className="order-success-main">
      <div className="order-success-card">
        <div className="success-header">
          <div className="success-badge">✓</div>
          <p className="success-house">FRANÇOIS GRÉGOIRE &bull; PARIS</p>
          <h1 className="success-title">MERCI POUR VOTRE COMMANDE</h1>
          <p className="success-subtitle">
            Your test order has been received. No payment was taken.
          </p>
        </div>

        <div className="order-meta-box">
          <div className="meta-col">
            <span className="meta-label">ORDER NUMBER</span>
            <span className="meta-val">#FG-{shortId}</span>
          </div>
          <div className="meta-col">
            <span className="meta-label">DATE & TIME</span>
            <span className="meta-val">{orderDate}</span>
          </div>
          <div className="meta-col">
            <span className="meta-label">STATUS</span>
            <span className="meta-val">Awaiting payment</span>
          </div>
          <div className="meta-col">
            <span className="meta-label">PAYMENT</span>
            <span className="meta-val">Not taken (test order)</span>
          </div>
        </div>

        <div className="success-section">
          <h2>SHIPPING DESTINATION</h2>
          <div className="shipping-details-card">
            <p>Your name, address and email are saved with the order. They are not shown here because anyone with this link can open the page.</p>
          </div>
        </div>

        <div className="success-section">
          <h2>ORDERED CREATIONS</h2>
          <div className="receipt-items-table">
            {order.orderItems.map((item) => (
              <div key={item.id} className="receipt-item-row">
                <img 
                  src={item.product.imageUrl} 
                  alt={item.product.name} 
                  className="receipt-thumb"
                />
                <div className="receipt-item-info">
                  <h3>{item.product.name}</h3>
                  <p className="receipt-brand">{item.product.brand}</p>
                  <p className="receipt-size">{item.product.size || '100ml Eau de Parfum'}</p>
                </div>
                <div className="receipt-item-qty">
                  Qty: {item.quantity}
                </div>
                <div className="receipt-item-price">
                  {formatPrice(item.price * item.quantity)}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="receipt-totals-box">
          <div className="tot-row">
            <span>Subtotal</span>
            <span>{formatPrice(order.totalAmount)}</span>
          </div>
          <div className="tot-row">
            <span>Express Courier Shipping</span>
            <span className="free-tag">Complimentary</span>
          </div>
          <div className="tot-row">
            <span>Discovery Sample (2ml)</span>
            <span className="free-tag">Included Free</span>
          </div>
          <div className="tot-divider"></div>
          <div className="tot-row final-total">
            <span>Order Total</span>
            <span>{formatPrice(order.totalAmount)}</span>
          </div>
        </div>

        <div className="success-footer-actions">
          <Link href="/catalog" className="return-catalog-btn">
            EXPLORE MORE FRAGRANCES &rarr;
          </Link>
          <Link href="/" className="return-home-btn">
            Return to Homepage
          </Link>
        </div>

        <div className="success-database-note">
          <small>
            ⚡ Order successfully recorded to live Neon PostgreSQL serverless database.
          </small>
        </div>
      </div>
    </main>
  );
}
