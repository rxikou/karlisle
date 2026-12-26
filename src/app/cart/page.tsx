"use client";

import Link from 'next/link';
import { useCartStore } from '@/store/cartStore';
import CartItem from '@/components/CartItem';
import { formatPrice } from '@/lib/utils';

export default function Cart() {
  const { items, removeItem, updateQuantity, getTotal, clearCart } = useCartStore();
  const total = getTotal();

  return (
    <main className="cart-page">
      <div className="cart-header-section">
        <h1 className="cart-title">YOUR SHOPPING BAG</h1>
        <p className="cart-subtitle">François Grégoire Haute Parfumerie</p>
      </div>

      {items.length === 0 ? (
        <div className="cart-empty-state">
          <p className="empty-message">Your shopping bag is currently empty.</p>
          <p className="empty-submessage">Discover our curated selection of niche and haute perfumery houses.</p>
          <Link href="/catalog" className="browse-catalog-btn">
            EXPLORE THE HOUSES
          </Link>
        </div>
      ) : (
        <div className="cart-container">
          <div className="cart-items-column">
            <div className="cart-items-header">
              <span>{items.reduce((acc, item) => acc + item.quantity, 0)} Fragrance(s) in Bag</span>
              <button onClick={clearCart} className="clear-cart-link">Clear Bag</button>
            </div>

            <div className="cart-items-list">
              {items.map((item) => (
                <CartItem
                  key={`${item.id}-${item.size ?? ''}`}
                  {...item}
                  onRemove={removeItem}
                  onUpdateQuantity={updateQuantity}
                />
              ))}
            </div>

            <div className="cart-perks">
              <div className="perk-item">
                <span className="perk-icon">✦</span>
                <div>
                  <strong>Complimentary 2ml Discovery Sample</strong>
                  <p>Hand-selected artisan sample included with every bottle.</p>
                </div>
              </div>
              <div className="perk-item">
                <span className="perk-icon">✦</span>
                <div>
                  <strong>Guaranteed Sourced Authenticity</strong>
                  <p>Direct from verified Paris distributors and boutique houses.</p>
                </div>
              </div>
            </div>
          </div>

          <div className="cart-summary-card">
            <h2>ORDER SUMMARY</h2>
            
            <div className="summary-row">
              <span>Subtotal</span>
              <span>{formatPrice(total)}</span>
            </div>
            
            <div className="summary-row">
              <span>Estimated Shipping</span>
              <span className="free-shipping">Complimentary</span>
            </div>

            <div className="summary-divider"></div>

            <div className="summary-row total-row">
              <span>Total</span>
              <span className="grand-total">{formatPrice(total)}</span>
            </div>

            <p className="tax-inclusive-notice">All prices inclusive of VAT & import duties.</p>

            <Link href="/checkout" className="checkout-btn">
              PROCEED TO CHECKOUT &rarr;
            </Link>

            <Link href="/catalog" className="continue-shopping-link">
              &larr; Continue Exploring Scents
            </Link>
          </div>
        </div>
      )}
    </main>
  );
}
