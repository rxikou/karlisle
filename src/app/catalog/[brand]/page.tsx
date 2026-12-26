import { notFound } from 'next/navigation';
import { prisma } from '@/lib/prisma';
import ProductCard from '@/components/ProductCard';

interface BrandMeta {
  title: string[];
  collectionName: string;
  bannerImg: string;
  description: string;
}

const brandMeta: Record<string, BrandMeta> = {
  'jean-paul-gaultier': {
    title: ['JEAN', 'PAUL', 'GAULTIER'],
    collectionName: 'LE MALE & LE BEAU COLLECTION',
    bannerImg: 'https://assets.boots.com/content/dam/boots/brands/brand---j/jean-paul-gaultier/jean-paul-gaultier-bt/2024_jean-paul-gaultier_bt/jean-paul-gaultier_bt_2024-08/2024-08_jean-paul-gaultier_brand-treatment_50-teaser_a-fragrance-for-every-personality_gaultier-divine.dam.ts%3D1723108758705.jpg',
    description: 'Iconic silhouettes, rebellious audacity, and unforgettable sillage from the enfant terrible of French haute couture.',
  },
  'maison-margiela': {
    title: ['MAISON', 'MARGIELA', 'REPLICA'],
    collectionName: 'REPLICA COLLECTION',
    bannerImg: 'https://beaumag.pl/wp-content/uploads/2024/07/maison-margiela-replica-afternoon-delight-perfumy-2024.jpg',
    description: 'Reproduction of familiar scents and moments of varying locations and periods. Fragrances that instantly evoke fond memories.',
  },
  'maison-francis-kurkdjian': {
    title: ['MAISON', 'FRANCIS', 'KURKDJIAN'],
    collectionName: 'SIGNATURE PARFUM COLLECTION',
    bannerImg: 'https://assets.vogue.com/photos/62baf1f21a0aae9ac9699b7c/master/pass/MFK-BR540-2022-70ml-duo-1080x1080-nologo.jpg',
    description: 'A fragrance wardrobe conceived in the pure tradition of French luxury perfumery, blending contemporary vision with timeless elegance.',
  },
};

export async function generateMetadata({
  params,
}: {
  params: Promise<{ brand: string }>;
}) {
  const { brand } = await params;
  const meta = brandMeta[brand];
  if (!meta) {
    return { title: 'House Not Found | François Grégoire' };
  }
  return {
    title: `${meta.title.join(' ')} | François Grégoire`,
    description: meta.description,
  };
}

export default async function BrandPage({
  params,
}: {
  params: Promise<{ brand: string }>;
}) {
  const { brand } = await params;
  const meta = brandMeta[brand];

  if (!meta) {
    notFound();
  }

  // Fetch products from Neon PostgreSQL
  const products = await prisma.product.findMany({
    where: { brandSlug: brand },
    orderBy: { createdAt: 'desc' },
  });

  return (
    <main>
      <div id="Banner-Photo2">
        <img src={meta.bannerImg} alt={meta.title.join(' ')} />
        <div className="text-overlay">
          {meta.title.map((line, i) => (
            <p key={i}>{line}</p>
          ))}
        </div>
      </div>

      <div id="brands-banner2">
        <p>{meta.collectionName}</p>
      </div>

      <div className="brand-intro-bar">
        <p>{meta.description}</p>
      </div>

      <div className="product-container">
        {products.map((product) => (
          <ProductCard
            key={product.id}
            id={product.id}
            slug={product.slug}
            name={product.name}
            brand={product.brand}
            price={product.price}
            imageUrl={product.imageUrl}
            size={product.size || undefined}
          />
        ))}
      </div>
    </main>
  );
}
