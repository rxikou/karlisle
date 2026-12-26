import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();

const products = [
  // Jean Paul Gaultier
  {
    slug: 'le-male-le-parfum',
    name: 'Le Male Le Parfum',
    brand: 'Jean Paul Gaultier',
    brandSlug: 'jean-paul-gaultier',
    collection: 'LE MALE COLLECTION',
    price: 5999,
    size: '125ml Eau de Parfum Intense',
    topNotes: 'Cardamom',
    heartNotes: 'Lavender, Iris',
    baseNotes: 'Vanilla, Oriental Accords, Noble Woods',
    imageUrl: 'https://medias.jeanpaulgaultier.com/cdn-cgi/image/width=500,quality=90,format=avif/medias/sys_master/images/hc3/hf6/9925812453406/9925812387870/9925812387870.png',
    description: 'Dressed in a commanding black officer’s jacket with gold trim, Le Male Le Parfum takes helm of the Le Male olfactory line with charisma and leadership. An intoxicating woody oriental trail that envelops the wearer in confident luxury.',
    featured: true,
  },
  {
    slug: 'le-male-elixir',
    name: 'Le Male Elixir',
    brand: 'Jean Paul Gaultier',
    brandSlug: 'jean-paul-gaultier',
    collection: 'LE MALE COLLECTION',
    price: 6399,
    size: '125ml Parfum',
    topNotes: 'Lavender, Mint',
    heartNotes: 'Vanilla, Benzoin',
    baseNotes: 'Honey, Tonka Bean, Smoky Tobacco',
    imageUrl: 'https://medias.jeanpaulgaultier.com/cdn-cgi/image/width=500,quality=90,format=avif/medias/sys_master/images/h9f/hf9/9640695791646/9640695726110/9640695726110.png',
    description: 'A scorching heatwave hits the deck! Le Male Elixir ignites the senses with glowing gold stripes and an intense, addictive concentration of warm honey, molten vanilla, and sweet tobacco.',
    featured: true,
  },
  {
    slug: 'ultra-male',
    name: 'Ultra Male',
    brand: 'Jean Paul Gaultier',
    brandSlug: 'jean-paul-gaultier',
    collection: 'LE MALE COLLECTION',
    price: 5999,
    size: '125ml Eau de Toilette Intense',
    topNotes: 'Crisp Pear, Lavender, Mint, Bergamot',
    heartNotes: 'Cinnamon, Clary Sage, Caraway',
    baseNotes: 'Black Vanilla Husk, Amber, Patchouli, Cedar',
    imageUrl: 'https://medias.jeanpaulgaultier.com/cdn-cgi/image/width=500,quality=90,format=avif/medias/sys_master/images/h02/haa/9530411712542/9530411647006/9530411647006.png',
    description: 'An irresistible power of seduction. Ultra Male plays with the contrast between juicy black pear, spicy cinnamon, and deep, decadent black vanilla.',
    featured: false,
  },
  {
    slug: 'le-beau-le-parfum',
    name: 'Le Beau Le Parfum',
    brand: 'Jean Paul Gaultier',
    brandSlug: 'jean-paul-gaultier',
    collection: 'LE BEAU COLLECTION',
    price: 6599,
    size: '125ml Eau de Parfum Intense',
    topNotes: 'Pineapple, Iris, Cypress, Ginger',
    heartNotes: 'Coconut, Woodsy Notes',
    baseNotes: 'Tonka Bean, Sandalwood, Ambergris',
    imageUrl: 'https://medias.jeanpaulgaultier.com/cdn-cgi/image/width=500,quality=90,format=avif/medias/sys_master/images/ha8/h10/9530413023262/9530412957726/9530412957726.png',
    description: 'Welcome to the tempting Garden of Eden. An intense woody amber composition featuring juicy fresh coconut, bright pineapple, and sensual tonka bean.',
    featured: false,
  },

  // Maison Margiela
  {
    slug: 'by-the-fireplace',
    name: 'By the Fireplace',
    brand: 'Maison Margiela',
    brandSlug: 'maison-margiela',
    collection: 'REPLICA COLLECTION',
    price: 7999,
    size: '100ml Eau de Toilette',
    topNotes: 'Cloves, Pink Pepper, Orange Blossom',
    heartNotes: 'Chestnut, Guaiac Wood, Juniper',
    baseNotes: 'Vanilla, Peru Balsam, Cashmeran',
    imageUrl: 'https://beaumag.pl/wp-content/uploads/2024/07/maison-margiela-replica-afternoon-delight-perfumy-2024.jpg',
    description: 'Chamonix, 1971. The memory of a cozy winter evening by the crackling hearth. Warm roasted chestnuts, billowing smoke, and comforting sweet vanilla blanket the senses.',
    featured: true,
  },
  {
    slug: 'jazz-club',
    name: 'Jazz Club',
    brand: 'Maison Margiela',
    brandSlug: 'maison-margiela',
    collection: 'REPLICA COLLECTION',
    price: 7999,
    size: '100ml Eau de Toilette',
    topNotes: 'Pink Pepper, Neroli, Primofiore Lemon',
    heartNotes: 'Dark Rum, Clary Sage, Java Vetiver Oil',
    baseNotes: 'Tobacco Leaf, Madagascar Vanilla, Styrax Resin',
    imageUrl: 'https://pinoyfragrance.com/cdn/shop/products/Maison-Martin-Margiela-Jazz-Club-EDT-1_1.jpg?v=1667741706',
    description: 'Brooklyn, 2013. The evocative ambiance of an exclusive jazz club: vintage leather armchairs, heady cocktails, and fragrant curls of pipe tobacco.',
    featured: true,
  },

  // Maison Francis Kurkdjian
  {
    slug: 'baccarat-rouge-540',
    name: 'Baccarat Rouge 540',
    brand: 'Maison Francis Kurkdjian',
    brandSlug: 'maison-francis-kurkdjian',
    collection: 'SIGNATURE COLLECTION',
    price: 15999,
    size: '70ml Eau de Parfum',
    topNotes: 'Grandiflorum Jasmine, Saffron',
    heartNotes: 'Bitter Almond, Cedarwood',
    baseNotes: 'Woody Musk, Ambergris Accord',
    imageUrl: 'https://www.franciskurkdjian.com/dw/image/v2/BJSB_PRD/on/demandware.static/-/Sites-mfk-master-catalog/default/dwf62a7f6b/Packshots%202022/Rouge%20540/PACKSHOT_ROUGE_540_70ML_EXT_VUE1-FACE_FOND-TRANSPARENT_460x460.png?sw=640&sh=640&strip=false',
    description: 'Luminous and ultra-sophisticated, Baccarat Rouge 540 lays on the skin like an amber, floral, and woody breeze. An iconic masterpiece celebrating timeless alchemy.',
    featured: true,
  },
  {
    slug: 'grand-soir',
    name: 'Grand Soir',
    brand: 'Maison Francis Kurkdjian',
    brandSlug: 'maison-francis-kurkdjian',
    collection: 'SIGNATURE COLLECTION',
    price: 13999,
    size: '70ml Eau de Parfum',
    topNotes: 'Spanish Cistus Labdanum',
    heartNotes: 'Benzoin from Siam',
    baseNotes: 'Brazilian Tonka Bean, Vanilla Amber Accord',
    imageUrl: 'https://assets.vogue.com/photos/62baf1f21a0aae9ac9699b7c/master/pass/MFK-BR540-2022-70ml-duo-1080x1080-nologo.jpg',
    description: 'Dress in your finest attire and lose yourself in the endless night of Paris. A decadent warm amber fragrance enriched with luminous vanilla and golden resin.',
    featured: true,
  },
];

async function main() {
  console.log('Seeding fragrance database on Neon PostgreSQL...');

  // Upsert all products
  for (const product of products) {
    await prisma.product.upsert({
      where: { slug: product.slug },
      update: product,
      create: product,
    });
    console.log(`Seeded: ${product.name} (${product.brand})`);
  }

  console.log('Database seeding completed successfully!');
}

main()
  .catch((e) => {
    console.error('Seeding error:', e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
