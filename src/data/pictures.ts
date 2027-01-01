import type { StaticImageData } from 'next/image';
import type { Slug } from '@/data/perfumes';
import type { ProductId } from '@/data/products';
import ilocos from '@/images/bottles/ilocos.webp';
import elemi from '@/images/bottles/elemi.webp';
import ylangSunrise from '@/images/bottles/ylang-sunrise.webp';
import burgosSt from '@/images/bottles/burgos-st.webp';
import dalayap from '@/images/bottles/dalayap.webp';
import saresa from '@/images/bottles/saresa.webp';
import ilocosBag from '@/images/bag/ilocos.webp';
import elemiBag from '@/images/bag/elemi.webp';
import ylangSunriseBag from '@/images/bag/ylang-sunrise.webp';
import burgosStBag from '@/images/bag/burgos-st.webp';
import dalayapBag from '@/images/bag/dalayap.webp';
import saresaBag from '@/images/bag/saresa.webp';
import sampleSetBag from '@/images/bag/sample-set.webp';
import ilocosShare from '@/images/share/ilocos.jpg';
import elemiShare from '@/images/share/elemi.jpg';
import ylangSunriseShare from '@/images/share/ylang-sunrise.jpg';
import burgosStShare from '@/images/share/burgos-st.jpg';
import dalayapShare from '@/images/share/dalayap.jpg';
import saresaShare from '@/images/share/saresa.jpg';

/** Bottles cut out of their background, so they stand on the page itself. */
export const bottles: Record<Slug, StaticImageData> = {
  ilocos,
  elemi,
  'ylang-sunrise': ylangSunrise,
  'burgos-st': burgosSt,
  dalayap,
  saresa,
};

/** The small pictures in the bag. */
export const bagPictures: Record<ProductId, StaticImageData> = {
  ilocos: ilocosBag,
  elemi: elemiBag,
  'ylang-sunrise': ylangSunriseBag,
  'burgos-st': burgosStBag,
  dalayap: dalayapBag,
  saresa: saresaBag,
  'sample-set': sampleSetBag,
};

/** The picture an app shows when someone shares a perfume's link. */
export const sharePictures: Record<Slug, StaticImageData> = {
  ilocos: ilocosShare,
  elemi: elemiShare,
  'ylang-sunrise': ylangSunriseShare,
  'burgos-st': burgosStShare,
  dalayap: dalayapShare,
  saresa: saresaShare,
};
