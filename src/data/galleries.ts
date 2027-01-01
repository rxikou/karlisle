import type { StaticImageData } from 'next/image';
import type { Slug } from '@/data/perfumes';
import ilocosWide from '@/images/perfumes/ilocos-wide.webp';
import ilocosTall from '@/images/perfumes/ilocos-tall.webp';
import ilocosAbove from '@/images/perfumes/ilocos-above.webp';
import ilocosSun from '@/images/perfumes/ilocos-sun.webp';
import ilocosOpen from '@/images/perfumes/ilocos-open.webp';
import ilocosLabel from '@/images/perfumes/ilocos-label.webp';
import ilocosPrint from '@/images/perfumes/ilocos-print.webp';
import ilocosPrintRight from '@/images/perfumes/ilocos-print-right.webp';
import elemiWide from '@/images/perfumes/elemi-wide.webp';
import elemiTall from '@/images/perfumes/elemi-tall.webp';
import elemiAbove from '@/images/perfumes/elemi-above.webp';
import elemiSun from '@/images/perfumes/elemi-sun.webp';
import elemiOpen from '@/images/perfumes/elemi-open.webp';
import elemiLabel from '@/images/perfumes/elemi-label.webp';
import elemiPrint from '@/images/perfumes/elemi-print.webp';
import elemiPrintRight from '@/images/perfumes/elemi-print-right.webp';
import ylangSunriseWide from '@/images/perfumes/ylang-sunrise-wide.webp';
import ylangSunriseTall from '@/images/perfumes/ylang-sunrise-tall.webp';
import ylangSunriseAbove from '@/images/perfumes/ylang-sunrise-above.webp';
import ylangSunriseSun from '@/images/perfumes/ylang-sunrise-sun.webp';
import ylangSunriseOpen from '@/images/perfumes/ylang-sunrise-open.webp';
import ylangSunriseLabel from '@/images/perfumes/ylang-sunrise-label.webp';
import ylangSunrisePrint from '@/images/perfumes/ylang-sunrise-print.webp';
import ylangSunrisePrintRight from '@/images/perfumes/ylang-sunrise-print-right.webp';
import burgosStWide from '@/images/perfumes/burgos-st-wide.webp';
import burgosStTall from '@/images/perfumes/burgos-st-tall.webp';
import burgosStAbove from '@/images/perfumes/burgos-st-above.webp';
import burgosStSun from '@/images/perfumes/burgos-st-sun.webp';
import burgosStOpen from '@/images/perfumes/burgos-st-open.webp';
import burgosStLabel from '@/images/perfumes/burgos-st-label.webp';
import burgosStPrint from '@/images/perfumes/burgos-st-print.webp';
import burgosStPrintRight from '@/images/perfumes/burgos-st-print-right.webp';
import dalayapWide from '@/images/perfumes/dalayap-wide.webp';
import dalayapTall from '@/images/perfumes/dalayap-tall.webp';
import dalayapAbove from '@/images/perfumes/dalayap-above.webp';
import dalayapSun from '@/images/perfumes/dalayap-sun.webp';
import dalayapOpen from '@/images/perfumes/dalayap-open.webp';
import dalayapLabel from '@/images/perfumes/dalayap-label.webp';
import dalayapPrint from '@/images/perfumes/dalayap-print.webp';
import dalayapPrintRight from '@/images/perfumes/dalayap-print-right.webp';
import saresaWide from '@/images/perfumes/saresa-wide.webp';
import saresaTall from '@/images/perfumes/saresa-tall.webp';
import saresaAbove from '@/images/perfumes/saresa-above.webp';
import saresaSun from '@/images/perfumes/saresa-sun.webp';
import saresaOpen from '@/images/perfumes/saresa-open.webp';
import saresaLabel from '@/images/perfumes/saresa-label.webp';
import saresaPrint from '@/images/perfumes/saresa-print.webp';
import saresaPrintRight from '@/images/perfumes/saresa-print-right.webp';

export interface Gallery {
  /** Scenes with what the perfume is made of. "tall" replaces "wide" on phones. */
  wide: StaticImageData;
  tall: StaticImageData;
  above: StaticImageData;
  /** Plain studio photos. */
  sun: StaticImageData;
  open: StaticImageData;
  /** The label's pattern, flat. */
  label: StaticImageData;
  /** The label up close on the bottle, with light from the left and the same from the right. */
  print: StaticImageData;
  printRight: StaticImageData;
}

export const galleries: Record<Slug, Gallery> = {
  ilocos: {
    wide: ilocosWide,
    tall: ilocosTall,
    above: ilocosAbove,
    sun: ilocosSun,
    open: ilocosOpen,
    label: ilocosLabel,
    print: ilocosPrint,
    printRight: ilocosPrintRight,
  },
  elemi: {
    wide: elemiWide,
    tall: elemiTall,
    above: elemiAbove,
    sun: elemiSun,
    open: elemiOpen,
    label: elemiLabel,
    print: elemiPrint,
    printRight: elemiPrintRight,
  },
  'ylang-sunrise': {
    wide: ylangSunriseWide,
    tall: ylangSunriseTall,
    above: ylangSunriseAbove,
    sun: ylangSunriseSun,
    open: ylangSunriseOpen,
    label: ylangSunriseLabel,
    print: ylangSunrisePrint,
    printRight: ylangSunrisePrintRight,
  },
  'burgos-st': {
    wide: burgosStWide,
    tall: burgosStTall,
    above: burgosStAbove,
    sun: burgosStSun,
    open: burgosStOpen,
    label: burgosStLabel,
    print: burgosStPrint,
    printRight: burgosStPrintRight,
  },
  dalayap: {
    wide: dalayapWide,
    tall: dalayapTall,
    above: dalayapAbove,
    sun: dalayapSun,
    open: dalayapOpen,
    label: dalayapLabel,
    print: dalayapPrint,
    printRight: dalayapPrintRight,
  },
  saresa: {
    wide: saresaWide,
    tall: saresaTall,
    above: saresaAbove,
    sun: saresaSun,
    open: saresaOpen,
    label: saresaLabel,
    print: saresaPrint,
    printRight: saresaPrintRight,
  },
};
