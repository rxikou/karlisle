"use client";

import { useState } from 'react';
import { useCartStore } from '@/store/cartStore';
import { useUiStore } from '@/store/uiStore';
import { MAX_QUANTITY } from '@/lib/limits';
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
  const [isAdding, setIsAdding] = useState(false);
  const addItem = useCartStore((state) => state.addItem);
  const showToast = useUiStore((state) => state.showToast);
  const size = product.size || '100ml Eau de Parfum';

  const handleAddToCart = () => {
    setIsAdding(true);
    addItem(
      {
        id: product.id,
        slug: product.slug,
        name: product.name,
        brand: product.brand,
        price: product.price,
        imageUrl: product.imageUrl,
        size,
      },
      quantity
    );

    showToast(`${product.name.toUpperCase()} (x${quantity})`, 'Added to your shopping bag');
    setTimeout(() => setIsAdding(false), 800);
  };

  return (
    <div className="product-pdp-actions">
      <div className="size-selector-section">
        <p className="action-label">BOTTLE SIZE & CONCENTRATION</p>
        <p>{size}. A complimentary 2ml discovery vial comes with your order.</p>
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
            onClick={() => setQuantity((q) => Math.min(MAX_QUANTITY, q + 1))}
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
