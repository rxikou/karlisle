import type { StaticImageData } from 'next/image';
import type { Slug } from '@/data/perfumes';
import cap from '@/images/home/cap.webp';
import elemi from '@/images/home/elemi.webp';
import open from '@/images/home/open.webp';
import elemiTall from '@/images/perfumes/elemi-tall.webp';
import elemiWide from '@/images/perfumes/elemi-wide.webp';
import ylangTall from '@/images/perfumes/ylang-sunrise-tall.webp';
import ylangWide from '@/images/perfumes/ylang-sunrise-wide.webp';
import capShare from '@/images/share/cap.jpg';
import elemiShare from '@/images/share/elemi.jpg';
import ylangShare from '@/images/share/ylang-sunrise.jpg';

export interface Part {
  title: string;
  text: readonly string[];
  /** Three numbers shown large under the text. */
  numbers?: readonly { value: string; text: string }[];
  /** Shows the six label patterns under the text. */
  labels?: true;
}

export interface Story {
  slug: string;
  title: string;
  intro: string;
  perfume: Slug;
  /** On the small cards. */
  photo: StaticImageData;
  alt: string;
  /** At the top of the story. */
  /** `share` is what an app shows when someone shares the story's link. */
  cover: { wide: StaticImageData; tall: StaticImageData; share: StaticImageData; alt: string };
  parts: readonly Part[];
  sources: readonly { name: string; href: string }[];
}

export const JOURNAL_INTRO = 'Each perfume starts from a place or a plant in the Philippines.';

/** The facts come from the sources listed with each story. */
export const stories: readonly Story[] = [
  {
    slug: 'why-ylang-ylang-is-picked-early',
    title: 'Why ylang-ylang is picked early',
    intro: 'The flowers give more oil in the morning than in the afternoon, so the work starts at six.',
    perfume: 'ylang-sunrise',
    photo: ylangTall,
    alt: 'A bottle of Ylang Sunrise and its reflection in still water',
    cover: { wide: ylangWide, tall: ylangTall, share: ylangShare, alt: 'A bottle of Ylang Sunrise in still water at sunrise' },
    parts: [
      {
        title: 'Two hours in the morning',
        text: [
          'At one farm in Aurora, on the east coast of Luzon, the flowers are picked between six and eight in the morning. Then the distilling starts.',
          'The trees are pruned so the flowers are easier to reach. A tree grown from seed takes three years to flower and five to reach full bloom.',
        ],
      },
      {
        title: 'What the day takes away',
        text: [
          'Researchers in Thailand picked flowers at three times of the day and compared the oil. By four in the afternoon, the same amount of flowers gave about a sixth less.',
          'Color matters too. Flowers on their way from green to yellow gave more oil than green ones, and more than fully yellow ones.',
          'There was one surprise. Flowers picked at eight and distilled the next morning gave more still, 0.67%.',
        ],
        numbers: [
          { value: '0.42%', text: 'oil from flowers picked at eight in the morning' },
          { value: '0.40%', text: 'from flowers picked at noon' },
          { value: '0.35%', text: 'from flowers picked at four in the afternoon' },
        ],
      },
      {
        title: 'Fifteen kilos, two small bottles',
        text: ['The still in Aurora takes 15 kilos of flowers. That makes two bottles of oil a day, 10 ml each.'],
      },
      {
        title: 'In the perfume',
        text: [
          'Ylang Sunrise begins with sea salt, the way the air does before you see the water. Then comes the flower, sweet and a little spicy. Coconut stays into the evening.',
        ],
      },
    ],
    sources: [
      {
        name: 'Manila Bulletin: a ylang-ylang farm in Aurora',
        href: 'https://mb.com.ph/2021/11/30/aurora-farm-grows-ylang-ylang-trees-and-makes-essential-oils-from-their-flowers',
      },
      {
        name: 'Acta Horticulturae 925: picking time and oil yield',
        href: 'https://agris.fao.org/search/en/providers/122535/records/65df45db63b8185d9cabebad',
      },
    ],
  },
  {
    slug: 'elemi-the-resin-from-the-philippines',
    title: 'Elemi, the resin from the Philippines',
    intro: 'It runs from the bark of one Philippine tree, and most of it ends up in perfume.',
    perfume: 'elemi',
    photo: elemi,
    alt: 'A bottle of Elemi among pale resin, bark and pink peppercorns',
    cover: { wide: elemiWide, tall: elemiTall, share: elemiShare, alt: 'A bottle of Elemi with bark behind it' },
    parts: [
      {
        title: 'One tree',
        text: [
          'The tree is Canarium luzonicum. In 1995, a report for the United Nations called the Philippines the only source of elemi sold between countries, and this tree probably the only one behind it.',
        ],
      },
      {
        title: 'Two centimeters at a time',
        text: [
          'Tappers use a sharp bolo and a wooden mallet. The first strip of bark they remove is 2 cm high and no more than 30 cm wide. The next strips go higher, until nobody can reach.',
          'Older records speak of 4 to 5 kilos of resin from one tree in a year.',
        ],
        numbers: [
          { value: '2 cm', text: 'the height of each strip of bark' },
          { value: '2 days', text: 'about the time between two strips' },
          { value: '2 weeks', text: 'until the resin is collected' },
        ],
      },
      {
        title: 'Like honey, then hard',
        text: [
          'Fresh elemi is oily and pale yellow or greenish, much like honey that has turned to crystals. In the air it loses part of its scent and hardens.',
        ],
      },
      {
        title: 'Where it goes',
        text: [
          'Most of it is distilled, and the oil goes into perfume. Around 1990, France bought up to three quarters of all the elemi the Philippines sold abroad. Some went into varnish, and at home people also burned it for light.',
        ],
      },
      {
        title: 'In the perfume',
        text: [
          'Elemi begins with pink pepper. Then comes the resin, somewhere between lemon and pine. Incense stays into the evening. On the label, the bark parts around two drops.',
        ],
      },
    ],
    sources: [
      {
        name: 'FAO, Gums, resins and latexes of plant origin: Elemi',
        href: 'https://plantuse.plantnet.org/en/Elemi_(FAO,_NWFP_6)',
      },
    ],
  },
  {
    slug: 'from-a-wave-to-a-bottle-cap',
    title: 'From a wave to a bottle cap',
    intro: 'The cap, the logo and all six labels are drawn with the same kind of line.',
    perfume: 'saresa',
    photo: open,
    alt: 'An open bottle of Saresa with its carved cap beside it',
    cover: { wide: cap, tall: cap, share: capShare, alt: 'A bottle cap up close, carved with irregular waves' },
    parts: [
      {
        title: 'No two the same',
        text: [
          'There are 44 waves around the cap. Each has its own width, and each grows wider and narrower on its way up. Even ridges would look like a machine part. Water never repeats itself, so the cap doesn’t either.',
        ],
      },
      {
        title: 'Dark, so you see the light',
        text: [
          'The first cap was lighter. We made it nearly black, because then the light catches only the top of each wave. You notice the shape before the color.',
        ],
      },
      {
        title: 'Six labels',
        text: [
          'On the labels, the waves turn into something from each perfume: a dune, bark, a sunrise, rain, a leaf, berries. Every pattern has two colors, and the name always sits in the same place below it.',
        ],
        labels: true,
      },
      {
        title: 'Made without a factory',
        text: [
          'Every Karlisle bottle starts as a 3D design. A small program draws the waves. The bottles, the light and the water are built in 3D and photographed there, the way you would in a studio.',
        ],
      },
    ],
    sources: [{ name: 'Poly Haven: the free scans of stone, bark and leather in our pictures', href: 'https://polyhaven.com' }],
  },
];

export const findStory = (slug: string) => stories.find((story) => story.slug === slug);
