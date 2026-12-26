"use client";

import Link from 'next/link';
import { useCartStore } from '@/store/cartStore';
import { useUiStore } from '@/store/uiStore';
import { formatPrice } from '@/lib/utils';

interface ProductCardProps {
  id: string;
  slug?: string;
  name: string;
  brand?: string;
  price: number;
  imageUrl: string;
  size?: string;
}

export default function ProductCard({
  id,
  slug,
  name,
  brand,
  price,
  imageUrl,
  size = '100ml Eau de Parfum',
}: ProductCardProps) {
  const addItem = useCartStore((state) => state.addItem);
  const showToast = useUiStore((state) => state.showToast);

  const productSlug = slug || id;

  const handleAddToCart = (e: React.MouseEvent) => {
    e.preventDefault();
    addItem({
      id,
      slug: productSlug,
      name,
      brand,
      price,
      imageUrl,
      size,
    });
    showToast(`${name.toUpperCase()}`, 'Added to your shopping bag');
  };

  return (
    <div className="product-card">
      <Link href={`/product/${productSlug}`} className="product-image-link">
        <div className="product-image-wrapper">
          <img src={imageUrl} alt={name} loading="lazy" />
        </div>
      </Link>
      
      <div className="product-info">
        {brand && <p className="product-brand">{brand.toUpperCase()}</p>}
        <Link href={`/product/${productSlug}`} className="product-name-link">
          <h2 className="product-name">{name.toUpperCase()}</h2>
        </Link>
        <p className="product-size">{size}</p>
        <p className="product-price">{formatPrice(price)}</p>
        
        <div className="product-card-buttons">
          <button 
            type="button" 
            className="add-to-cart-btn"
            onClick={handleAddToCart}
          >
            ADD TO BAG
          </button>
          <Link href={`/product/${productSlug}`} className="view-details-link">
            DISCOVER SCENT &rarr;
          </Link>
        </div>
      </div>
    </div>
  );
}
