/** The six perfumes. Every page reads names, notes, stories and prices from here. */

export const slugs = ['ilocos', 'elemi', 'ylang-sunrise', 'burgos-st', 'dalayap', 'saresa'] as const;
export type Slug = (typeof slugs)[number];

export interface Note {
  name: string;
  /** Shown when the note is pointed at or chosen. At least 4.5 to 1 on paper. */
  color: string;
  text: string;
}

export interface Perfume {
  slug: Slug;
  name: string;
  /** The three notes, the most important one first. */
  summary: string;
  story: string;
  /** In the order you smell them: first minutes, next few hours, into the evening. */
  notes: readonly [Note, Note, Note];
  label: { title: string; text: string };
  /** Ends of the photo descriptions, after the perfume's name. */
  photos: { wide: string; tall: string; above: string };
}

export const perfumes: readonly Perfume[] = [
  {
    slug: 'ilocos',
    name: 'Ilocos',
    summary: 'Tobacco leaf, rum, vanilla',
    story:
      'The truck stops at the dunes just before sunset. Someone pours the rum. Your shirt still smells of the tobacco barn, sweet as vanilla.',
    notes: [
      { name: 'Rum', color: '#9a4a12', text: 'Dark and sweet, with a quick burn.' },
      { name: 'Tobacco leaf', color: '#6f5420', text: 'Dry golden leaf with a touch of honey.' },
      { name: 'Vanilla', color: '#84641f', text: 'Whole pods, more wood than sugar.' },
    ],
    label: {
      title: 'Dunes on the label',
      text: 'The waves climb slowly and fall away steeply, the way wind shapes sand on the Ilocos coast.',
    },
    photos: {
      wide: 'on rippled sand, with a tall dune behind it',
      tall: 'on sand, with wind blowing off a dune',
      above: 'from above, with tobacco leaves and vanilla pods on sand',
    },
  },
  {
    slug: 'elemi',
    name: 'Elemi',
    summary: 'Manila elemi, pink pepper, incense',
    story:
      'They cut the bark at dusk. By morning the resin has run, pale and bright. You warm a piece in your hand: pepper first, then the incense of an old church.',
    notes: [
      { name: 'Pink pepper', color: '#b03a55', text: 'Bright and dry, with a small bite.' },
      { name: 'Manila elemi', color: '#8a6100', text: 'Fresh resin, somewhere between lemon and pine.' },
      { name: 'Incense', color: '#6d5784', text: 'Cool smoke that stays in your scarf.' },
    ],
    label: {
      title: 'Resin on the label',
      text: 'Upright waves of bark. Two of them swell into drops of resin, and the rest flow around them.',
    },
    photos: {
      wide: 'with bark behind it',
      tall: 'among bark, resin and pink peppercorns',
      above: 'from above, with resin, bark and pink peppercorns',
    },
  },
  {
    slug: 'ylang-sunrise',
    name: 'Ylang Sunrise',
    summary: 'Ylang-ylang, coconut, sea salt',
    story:
      'You reach the ylang-ylang before the sun does and pick while the flowers are cool. Down on the beach, someone splits a coconut. There is salt in the air.',
    notes: [
      { name: 'Sea salt', color: '#2f6c86', text: 'Cool and clean, like the air before you see the water.' },
      { name: 'Ylang-ylang', color: '#985900', text: 'A rich yellow flower, sweet and a little spicy.' },
      { name: 'Coconut', color: '#7d6147', text: 'Soft and creamy, close to the skin.' },
    ],
    label: {
      title: 'A sunrise on the label',
      text: 'The waves fan out from one point, like petals opening or the sun coming up.',
    },
    photos: {
      wide: 'on a rock in still water at sunrise',
      tall: 'and its reflection, with ylang-ylang and coconut',
      above: 'from above, with ylang-ylang flowers, coconut and sea salt',
    },
  },
  {
    slug: 'burgos-st',
    name: 'Burgos St.',
    summary: 'Wet pavement, leather, smoke',
    story:
      'The rain stops at midnight. Your leather jacket is soaked and the pavement shines. In a doorway, someone strikes a match. The smoke follows you home.',
    notes: [
      { name: 'Wet pavement', color: '#3a5578', text: 'Rain on stone that is still warm.' },
      { name: 'Leather', color: '#7f3d22', text: 'Worn, dark and slightly sweet.' },
      { name: 'Smoke', color: '#59636d', text: 'A struck match, then a thin thread of it.' },
    ],
    label: {
      title: 'Rain on the label',
      text: 'Slanting waves of rain bend around one puddle, with a few loose drops.',
    },
    photos: {
      wide: 'on wet cobblestones at night',
      tall: 'in the rain, with street lamps behind it',
      above: 'from above, with leather and fallen leaves on wet stones',
    },
  },
  {
    slug: 'dalayap',
    name: 'Dalayap',
    summary: 'Dalayap zest, green leaf, vetiver',
    story:
      'Your grandmother sends you out for one dalayap. You scratch the peel, tear a leaf, and come back with green on your hands and earth on your knees.',
    notes: [
      { name: 'Dalayap zest', color: '#4d7410', text: 'Sharp and fragrant, brighter than lemon.' },
      { name: 'Green leaf', color: '#2f6f3e', text: 'A leaf torn in half, sap and all.' },
      { name: 'Vetiver', color: '#54682d', text: 'Dry roots and clean earth.' },
    ],
    label: {
      title: 'A leaf on the label',
      text: 'The waves rise from a center line, like the veins of a dalayap leaf.',
    },
    photos: {
      wide: 'with water splashing across it and limes in the air',
      tall: 'with water rising around it',
      above: 'from above, with limes, slices and leaves',
    },
  },
  {
    slug: 'saresa',
    name: 'Saresa',
    summary: 'Saresa berry, brown sugar, musk',
    story:
      'After school you climb the saresa tree for the reddest berries. They taste of brown sugar. You come down with sticky hands, the sun still warm on your skin.',
    notes: [
      { name: 'Saresa berry', color: '#a81f3c', text: 'Soft and sweet, a little like cotton candy.' },
      { name: 'Brown sugar', color: '#8f4f1d', text: 'Toasted, with a hint of caramel.' },
      { name: 'Musk', color: '#855a5c', text: 'Clean, warm skin.' },
    ],
    label: {
      title: 'Berries on the label',
      text: 'The waves close into rings, like a handful of ripe berries seen from above.',
    },
    photos: {
      wide: 'behind berries, leaves and brown sugar',
      tall: 'among berries, a white flower and brown sugar',
      above: 'from above, with berries from green to red',
    },
  },
];

const bySlug = new Map<string, Perfume>(perfumes.map((perfume) => [perfume.slug, perfume]));

export const findPerfume = (slug: string) => bySlug.get(slug);

export function getPerfume(slug: Slug): Perfume {
  return bySlug.get(slug)!;
}

/** All 18 notes from A to Z. Each one is in only one perfume. */
export const allNotes = perfumes
  .flatMap((perfume) => perfume.notes.map((note) => ({ ...note, slug: perfume.slug })))
  .sort((a, b) => a.name.localeCompare(b.name, 'en'));
