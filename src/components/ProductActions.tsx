"use client";

import { useState } from 'react';
import { useCartStore } from '@/store/cartStore';
import { useUiStore } from '@/store/uiStore';
import Link from 'next/link';

interface ProductActionsProps {
  product: {
    id: string;
    slug: string;
    name: string;
    brand: string;
    price: number;
    imageUrl: string;
    size?: string | null;
  };
}

export default function ProductActions({ product }: ProductActionsProps) {
  const [quantity, setQuantity] = useState(1);
  const [selectedSize, setSelectedSize] = useState(product.size || '100ml Eau de Parfum');
  const [isAdding, setIsAdding] = useState(false);
  const addItem = useCartStore((state) => state.addItem);
  const showToast = useUiStore((state) => state.showToast);

  const handleAddToCart = () => {
    setIsAdding(true);
    for (let i = 0; i < quantity; i++) {
      addItem({
        id: product.id,
        slug: product.slug,
        name: product.name,
        brand: product.brand,
        price: product.price,
        imageUrl: product.imageUrl,
        size: selectedSize,
      });
    }

    showToast(`${product.name.toUpperCase()} (x${quantity})`, 'Added to your shopping bag');
    setTimeout(() => setIsAdding(false), 800);
  };

  return (
    <div className="product-pdp-actions">
      <div className="size-selector-section">
        <label className="action-label">BOTTLE SIZE & CONCENTRATION</label>
        <div className="size-options">
          <button
            type="button"
            className={`size-pill ${selectedSize === product.size ? 'active' : ''}`}
            onClick={() => setSelectedSize(product.size || '100ml Eau de Parfum')}
          >
            {product.size || '100ml Full Bottle'}
          </button>
          <button
            type="button"
            className={`size-pill ${selectedSize === '2ml Discovery Vial' ? 'active' : ''}`}
            onClick={() => setSelectedSize('2ml Discovery Vial')}
          >
            2ml Discovery Vial (Included Free)
          </button>
        </div>
      </div>

      <div className="pdp-buy-row">
        <div className="pdp-qty-picker">
          <button
            type="button"
            onClick={() => setQuantity((q) => Math.max(1, q - 1))}
            aria-label="Decrease quantity"
          >
            -
          </button>
          <span>{quantity}</span>
          <button
            type="button"
            onClick={() => setQuantity((q) => q + 1)}
            aria-label="Increase quantity"
          >
            +
          </button>
        </div>

        <button
          type="button"
          className="pdp-add-btn"
          onClick={handleAddToCart}
          disabled={isAdding}
        >
          {isAdding ? 'ADDING TO BAG...' : 'ADD TO BAG'}
        </button>
      </div>

      <div className="pdp-secondary-actions">
        <Link href="/cart" className="pdp-quick-cart-link">
          Proceed Directly to Bag &rarr;
        </Link>
      </div>
    </div>
  );
}
