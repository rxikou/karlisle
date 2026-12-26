"use client";

import Link from 'next/link';
import { formatPrice } from '@/lib/utils';

interface CartItemProps {
  id: string;
  slug?: string;
  name: string;
  brand?: string;
  price: number;
  imageUrl: string;
  size?: string;
  quantity: number;
  onRemove: (id: string) => void;
  onUpdateQuantity: (id: string, quantity: number) => void;
}

export default function CartItem({
  id,
  slug,
  name,
  brand,
  price,
  imageUrl,
  size,
  quantity,
  onRemove,
  onUpdateQuantity,
}: CartItemProps) {
  return (
    <div className="cart-item">
      <div className="cart-item-img-wrap">
        <img src={imageUrl} alt={name} />
      </div>
      <div className="cart-item-details">
        {brand && <p className="cart-item-brand">{brand.toUpperCase()}</p>}
        {slug ? (
          <Link href={`/product/${slug}`} className="cart-item-title-link">
            <h2>{name}</h2>
          </Link>
        ) : (
          <h2>{name}</h2>
        )}
        <p className="cart-item-size">{size || '100ml Eau de Parfum'}</p>
        <div className="cart-item-price">{formatPrice(price)}</div>
      </div>
      <div className="cart-item-actions">
        <div className="quantity-selector">
          <button 
            type="button" 
            className="qty-btn"
            onClick={() => onUpdateQuantity(id, Math.max(1, quantity - 1))}
            disabled={quantity <= 1}
          >
            -
          </button>
          <span className="qty-value">{quantity}</span>
          <button 
            type="button" 
            className="qty-btn"
            onClick={() => onUpdateQuantity(id, quantity + 1)}
          >
            +
          </button>
        </div>
        <button 
          type="button" 
          className="remove-btn" 
          onClick={() => onRemove(id)}
        >
          Remove
        </button>
      </div>
    </div>
  );
}
