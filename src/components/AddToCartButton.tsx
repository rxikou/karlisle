"use client";

import { useCartStore } from '@/store/cartStore';

interface Props {
  id: string;
  name: string;
  price: number;
  imageUrl: string;
}

export default function AddToCartButton({ id, name, price, imageUrl }: Props) {
  const addItem = useCartStore((state) => state.addItem);

  return (
    <button 
      style={{
        marginTop: '10px',
        padding: '10px 20px',
        backgroundColor: '#222',
        color: '#fff',
        border: 'none',
        cursor: 'pointer',
        fontFamily: "'Roboto Mono', monospace"
      }}
      onClick={() => addItem({ id, name, price, imageUrl })}
    >
      ADD TO CART
    </button>
  );
}
