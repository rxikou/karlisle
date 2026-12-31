export const BANNER_KEY = 'karlisle-banner';

/** Runs before the first paint, so a banner closed earlier never flashes. */
export const BANNER_SCRIPT = `try{if(sessionStorage.getItem('${BANNER_KEY}'))document.documentElement.dataset.banner='closed'}catch{}`;
