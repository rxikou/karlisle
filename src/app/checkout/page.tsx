"use client";

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useCartStore } from '@/store/cartStore';
import { formatPrice } from '@/lib/utils';
import { createOrderAction } from '@/app/actions/checkout';

export default function CheckoutPage() {
  const router = useRouter();
  const { items, getTotal, clearCart } = useCartStore();

  const [form, setForm] = useState({
    customerName: '',
    customerEmail: '',
    shippingAddress: '',
    city: 'Metro Manila',
    postalCode: '1200',
    paymentMethod: 'gcash',
  });

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');

  const total = getTotal();

  const handleFillDemoData = () => {
    setForm({
      customerName: 'Gabriel Alcantara',
      customerEmail: 'gabriel.alcantara@example.ph',
      shippingAddress: 'Unit 18B, Tower 2, One Serendra, BGC',
      city: 'Taguig City, Metro Manila',
      postalCode: '1634',
      paymentMethod: 'gcash',
    });
    setErrorMessage('');
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (items.length === 0) {
      setErrorMessage('Your bag is empty.');
      return;
    }

    setIsSubmitting(true);
    setErrorMessage('');

    try {
      const response = await createOrderAction({
        customerName: form.customerName,
        customerEmail: form.customerEmail,
        shippingAddress: form.shippingAddress,
        city: form.city,
        postalCode: form.postalCode,
        items: items.map((i) => ({
          productId: i.id,
          quantity: i.quantity,
        })),
      });

      if (!response.success || !response.orderId) {
        setErrorMessage(response.error || 'Checkout failed. Please try again.');
        setIsSubmitting(false);
        return;
      }

      clearCart();
      router.push(`/order-success/${response.orderId}`);
    } catch (err) {
      console.error(err);
      setErrorMessage('An unexpected error occurred. Please try again.');
      setIsSubmitting(false);
    }
  };

  if (items.length === 0) {
    return (
      <main className="checkout-empty-state">
        <h1>CHECKOUT</h1>
        <p>Your shopping bag is empty.</p>
        <Link href="/catalog" className="browse-catalog-btn">
          EXPLORE THE CATALOG &rarr;
        </Link>
      </main>
    );
  }

  return (
    <main className="checkout-main">
      <div className="checkout-header">
        <h1>SECURE CHECKOUT</h1>
        <p className="checkout-house-tag">FRANÇOIS GRÉGOIRE &bull; PARIS & MANILA</p>
      </div>

      <div className="checkout-grid">
        {/* Left Column: Checkout Details Form */}
        <div className="checkout-form-column">
          <div className="demo-fill-card">
            <div>
              <strong>Quick Evaluation Shortcut</strong>
              <p>Testing the project? Auto-fill realistic customer details with one click.</p>
            </div>
            <button
              type="button"
              className="demo-fill-btn"
              onClick={handleFillDemoData}
            >
              Fill Demo Data
            </button>
          </div>

          <form onSubmit={handleSubmit} className="checkout-form">
            <h2 className="section-title">1. CONTACT & SHIPPING INFORMATION</h2>

            <div className="form-group">
              <label htmlFor="customerName">Full Recipient Name</label>
              <input
                id="customerName"
                type="text"
                required
                placeholder="e.g. Gabriel Alcantara"
                value={form.customerName}
                onChange={(e) => setForm({ ...form, customerName: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label htmlFor="customerEmail">Email Address (for order receipt & tracking)</label>
              <input
                id="customerEmail"
                type="email"
                required
                placeholder="e.g. gabriel@example.ph"
                value={form.customerEmail}
                onChange={(e) => setForm({ ...form, customerEmail: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label htmlFor="shippingAddress">Delivery Address</label>
              <input
                id="shippingAddress"
                type="text"
                required
                placeholder="Unit / Street / Building / Subdivision"
                value={form.shippingAddress}
                onChange={(e) => setForm({ ...form, shippingAddress: e.target.value })}
              />
            </div>

            <div className="form-row">
              <div className="form-group half">
                <label htmlFor="city">City / Province</label>
                <input
                  id="city"
                  type="text"
                  required
                  placeholder="e.g. Taguig City"
                  value={form.city}
                  onChange={(e) => setForm({ ...form, city: e.target.value })}
                />
              </div>
              <div className="form-group half">
                <label htmlFor="postalCode">Postal Code</label>
                <input
                  id="postalCode"
                  type="text"
                  required
                  inputMode="numeric"
                  pattern="[0-9]{4}"
                  title="Four digits"
                  placeholder="e.g. 1634"
                  value={form.postalCode}
                  onChange={(e) => setForm({ ...form, postalCode: e.target.value })}
                />
              </div>
            </div>

            <h2 className="section-title">2. PAYMENT METHOD SIMULATION</h2>

            <div className="payment-options">
              <label className={`payment-pill ${form.paymentMethod === 'gcash' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="payment"
                  value="gcash"
                  checked={form.paymentMethod === 'gcash'}
                  onChange={() => setForm({ ...form, paymentMethod: 'gcash' })}
                />
                <div>
                  <strong>GCash / Maya (Simulated)</strong>
                  <p>Fast mobile e-wallet settlement</p>
                </div>
              </label>

              <label className={`payment-pill ${form.paymentMethod === 'card' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="payment"
                  value="card"
                  checked={form.paymentMethod === 'card'}
                  onChange={() => setForm({ ...form, paymentMethod: 'card' })}
                />
                <div>
                  <strong>Credit / Debit Card (Visa, Mastercard)</strong>
                  <p>Encrypted test simulation</p>
                </div>
              </label>

              <label className={`payment-pill ${form.paymentMethod === 'cod' ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="payment"
                  value="cod"
                  checked={form.paymentMethod === 'cod'}
                  onChange={() => setForm({ ...form, paymentMethod: 'cod' })}
                />
                <div>
                  <strong>Cash on Delivery (Metro Manila)</strong>
                  <p>Pay upon courier handover</p>
                </div>
              </label>
            </div>

            <p>This is a test order. No payment is taken.</p>

            {errorMessage && (
              <div className="checkout-error-banner" role="alert">
                {errorMessage}
              </div>
            )}

            <button
              type="submit"
              className="place-order-btn"
              disabled={isSubmitting}
            >
              {isSubmitting ? 'PLACING ORDER...' : `PLACE TEST ORDER • ${formatPrice(total)}`}
            </button>
          </form>
        </div>

        {/* Right Column: Order Review Summary */}
        <div className="checkout-summary-column">
          <div className="order-review-card">
            <h2>ORDER SUMMARY ({items.length} ITEM{items.length === 1 ? '' : 'S'})</h2>
            
            <div className="checkout-items-mini-list">
              {items.map((item) => (
                <div key={`${item.id}-${item.size ?? ''}`} className="checkout-item-mini">
                  <img src={item.imageUrl} alt={item.name} />
                  <div className="mini-info">
                    <h4>{item.name}</h4>
                    <p className="mini-meta">{item.brand} &bull; {item.size || '100ml'}</p>
                    <p className="mini-qty">Qty: {item.quantity}</p>
                  </div>
                  <div className="mini-price">
                    {formatPrice(item.price * item.quantity)}
                  </div>
                </div>
              ))}
            </div>

            <div className="summary-calc">
              <div className="calc-row">
                <span>Subtotal</span>
                <span>{formatPrice(total)}</span>
              </div>
              <div className="calc-row">
                <span>Express Insured Shipping</span>
                <span className="free-tag">Complimentary</span>
              </div>
              <div className="calc-row">
                <span>Discovery Vial (2ml)</span>
                <span className="free-tag">Complimentary</span>
              </div>
              <div className="calc-divider"></div>
              <div className="calc-row grand-total-row">
                <span>Total Due</span>
                <span>{formatPrice(total)}</span>
              </div>
            </div>

            <div className="checkout-guarantee">
              <p>🔒 <strong>Secure Order Processing</strong></p>
              <p>Orders recorded into Neon serverless PostgreSQL database.</p>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
