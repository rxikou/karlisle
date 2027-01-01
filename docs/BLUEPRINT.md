# Karlisle: website blueprint

Status: home page approved and first real pages built 2026-12-31. Brand chosen 2026-12-30. First written 2026-12-26.

**What changed on 2026-12-30:** the shop has a new brand, Karlisle, which replaces François Grégoire. It is a portfolio piece meant to win clients, so the plan is now a focused shop that can be finished and polished. It is a minimal luxury shop. The live 3D ideas moved to a separate future project in the `modern-3d-ecommerce` folder, outside this repo. The status of phase 0 is in section 3.

## 1. The idea in one paragraph

Karlisle is an original perfume brand with six perfumes in one simple glass bottle. **Its sign is the wave**: irregular waves in the round logo, carved into the cap and pressed into the box and label. The website is calm, on warm white paper, with large pictures, clear lettering and a fast path to buying. Colour comes only from the perfume in the bottle.

### Decisions already made

| Topic | Decision |
|---|---|
| Name | Karlisle |
| Logo | Round stamp of irregular waves above KARLISLE in spaced capitals, with a small wave as the bar of the A. Vector files in `docs/brand/logo/final/` |
| Bottle | Straight glass cylinder, wide dark metal cap carved with waves, white label |
| Typography | Jost for everything |
| Mood | Minimal luxury. Warm white paper on every page, near-black text. White only for the bag |
| Audience | Shop owners who might hire us. The look, easy buying, phones and speed come first |
| Shop size | Focused shop: browse, buy with a test payment, see the order. No customer accounts and no admin |
| Imagery | Still pictures rendered from one bottle design that we own. No live 3D on the site |
| Motion | The paper is plain until the pointer moves over it. Carved waves then rise slowly and softly under it, stay while it rests and sink back, as on Immersive Garden but fainter. Faint patches also appear by themselves about every 2 seconds, each time somewhere new and away from the pointer. The waves themselves never move. On hover, black buttons turn into the carved cap, slightly lighter than the button, and outline buttons into carved paper. Text buttons and the chosen note stand on a still wave, never a straight line. Menu words get the small wave when pointed at. Everything else only fades |
| Extras | Sample set (one vial of each perfume, ₱1,450), gift option, journal |
| Way of working | Mock up the key pages, get them approved, then build |
| Git | Create `staging` from `main`, then work on feature branches |

The brand standard for the whole website is `docs/brand/index.html`, written by `design/brandpage.py`. Every new page follows it. It loads the website's own styles, so it always shows the real buttons, type and waves.

**Rejected, so not to bring back:** the name François Grégoire, tinted pages and rooms per perfume, capiz-window light, the square bottle, Ysabeau with EB Garamond, Gloock, and the upright and slanted Source Serif pairing (too close to Maison Crivelli).

**Decided:** irregular waves everywhere, on the cap, box, label and website.

### The range

Names chosen on 2026-12-30. The notes and colours were matched to them. All names would need a trademark check before public use, and so does "Karlisle": "Carlisle" is a Parfums de Marly perfume.

| Perfume | Main notes | Colour in the bottle |
|---|---|---|
| Ilocos | tobacco leaf, rum, vanilla | tobacco brown |
| Elemi | Manila elemi, pink pepper, incense | pale gold |
| Ylang Sunrise | ylang-ylang, coconut, sea salt | sunrise coral |
| Burgos St. | wet pavement, leather, smoke | dusk blue |
| Dalayap | dalayap zest, green leaf, vetiver | soft green |
| Saresa | saresa berry, brown sugar, musk | cherry red |

## 2. What the references teach us

### The picks that lead the design

You rated 20 sites on 2026-12-30 (`docs/references/`). These eight lead this site:

| Reference | What you liked | How we use it |
|---|---|---|
| Vyrao | Simplicity and subtle colours | Plain paper pages. Colour comes only from the perfume |
| Maison Crivelli | Colour, lettering pairing, simple structure | A simple page structure. Our lettering stays clearly different |
| Floraïku | Colour combinations, the brand's own artwork | The wave is our own artwork, with no stock photos |
| Matière Première | Structure, premium and minimal | Few sections, one idea in each |
| Perfumer H | Works when there are many photos | A matching picture set for all six perfumes |
| ORMAIE | Simple | A plain perfume page with the buying choices in one column |
| Abel | Colours that blend with the pictures, good motion | Calm pictures with slow fades |
| Khamsa | Structure | Picture, products, story, in that order |

Bílkovi Winery, Chawan, Oryzo, Esther Rum and Immersive Garden were also loved. They belong to the 3D project.

### Earlier research

| Reference | What is verified | What we take from it |
|---|---|---|
| [Cartier, Into the Wild](https://www.awwwards.com/sites/cartier-into-the-wild-1), Immersive Garden | Awwwards nominee, 26 Nov 2026. Three.js and GLSL. Lists "Drag Reveal", "Click Transition" and "Cursor Motion" as separate elements | Build each interaction as its own named, testable piece |
| [Emotion Agency](https://tympanus.net/codrops/2026/12/18/emotion-agency/), Codrops | Draggable curved wall of 48 glass panels on desktop | Moved to the 3D project |
| [197 Historias Ilustradas](https://tympanus.net/codrops/2026/12/21/197-historias-ilustradas/), Codrops | The team tried a curved WebGL grid and dropped it | Moved to the 3D project |
| [BlackPepper, Comme des Garçons](https://www.awwwards.com/sites/blackpepper), 84.Paris | Site of the Day, 21 Jan 2017. Creativity scored 7.7, usability 6.17 | One perfume can own a whole world, but usability is where such sites lose points |
| [Amaffi](https://videinfra.com/work/amaffi), Vide Infra | "Aroma wizard" by aroma, ingredient and occasion | Offer a guided route beside the visual one |
| [Abel](https://abelfragrance.com/), Studio Almond | [Honorable Mention, 3 Jul 2025](https://www.awwwards.com/sites/abel-fragrance). Scent families in the menu, a quiz and a trial kit | Plain scent-family links belong in the normal menu |
| [Le Labo](https://www.lelabofragrances.com/) | Personalised label step, 3 x 7 ml discovery set, refills | Make personalising part of buying |
| [Diptyque](https://www.diptyqueparis.com/) | Build-your-own set of five. One-line story on each card | Discovery set builder, one-line taglines |
| [Byredo](https://www.byredo.com/) | Gift finder, samples and wrapping listed as services | Treat gifting as a route, not a checkbox |

**The opening for us:** of the four storefronts I could read (Byredo, Le Labo, Diptyque, Abel), only Abel puts scent families in its menu. I saw no way to browse by ingredient on any of them. Matière Première, reviewed later, does offer it.

Not reviewed: Aesop blocked automated visits. Officine Universelle Buly, Perfumer H and Fueguia 1833 were reviewed later, in `docs/references/`. The pages in this table were read as text, so judge their motion yourself by opening the links.

## 3. Where the project stands today

**Built on 2026-12-31:** the home page, six perfume pages, three stories, the menu, the bag, and pages for "not found" and "something went wrong". The old shop, its photos and its styles are gone from the site; they are still in the git history.

**Built on 2027-01-01:** the sundial on each perfume page, the sample set page, the gift message, checkout with a test payment, and the order page.

The lists below describe the old shop, as it was found on 2026-12-26.

### Must fix before anything is public

**Phase 0 status, 2026-12-26:** 1, 2, 4, 5 and 6 are fixed. For 3, orders are now saved as `PENDING_PAYMENT`; payment itself is built in phase 4. For 7, the photos go when our own perfumes replace them in phase 3. Builds no longer need the database.

| # | Problem | Where |
|---|---|---|
| 1 | Next.js 16.2.10 has published critical advisories, including remote code execution on Windows-hosted servers and through AVIF images. `npm audit` names 16.5.3 as the fix | `package.json` |
| 2 | Quantity is never checked on the server. A negative number would lower the order total | `src/app/actions/checkout.ts:43` |
| 3 | Orders are saved as `CONFIRMED` with no payment, and the chosen payment method is discarded | `src/app/actions/checkout.ts:62` |
| 4 | Anyone with an order link can see the name, address and email | `src/app/order-success/[orderId]/page.tsx:18` |
| 5 | The 2 ml vial marked "Included Free" is added at the full bottle price | `src/components/ProductActions.tsx:35` |
| 6 | The bag merges different sizes of the same perfume into one line | `src/store/cartStore.ts:31` |
| 7 | Product photos load from the brands' and retailers' own servers | `prisma/seed.ts`, `Header.tsx`, `page.tsx` |

### Should fix during the revamp

- **Builds can fail at random.** One of two identical builds failed because the database was unreachable. The likely cause is Neon waking from idle.
- **The home page is frozen at build time**, so a price change would not show until the next deployment.
- **Money is stored as a decimal float**, which can cause rounding errors (`prisma/schema.prisma:16`, `:36`, `:49`).
- **The site makes claims nothing in the code supports:** a confirmation email, temperature-controlled delivery, a flagship atelier, genuine-import badges, and a 10% newsletter discount whose form discards the address.
- **The hero video is 18.9 MB**, and the stylesheet has no reduced-motion handling.
- **The mobile menu button is a `div`**, so keyboard users cannot open it (`src/components/Header.tsx:24`).
- **The checkout button prints `&bull;` as text** (`src/app/checkout/page.tsx:236`).
- **`prisma/dev.db` is an empty leftover** (zero rows, not referenced) that is not ignored by git.
- **There are no error, loading, not-found, sitemap or robots files.** Styling is one 2,914-line stylesheet.

## 4. The experience

### Site map

| Route | Purpose |
|---|---|
| `/` | Home page: the six names, the story, the note finder, the journal and the sample set. Story and By note in the menu lead to their sections here, so they need no pages of their own. `/perfumes` leads here too. Built |
| `/perfumes/[slug]` | Perfume page. Built |
| `/journal` | The three stories together, laid out as on the home page. Built |
| `/journal/[slug]` | One story, with the other two and "All stories" at the end. Built |
| `/sample-set` | Six vials in a box, one of each. Built |
| `/checkout` | One page: contact, delivery, gift, payment. Built |
| `/order/[token]` | What was ordered. Built |
| `/about-this-project` | The case study, for visitors who might hire us |

The bag is a panel that opens over any page. The banner is one thin line, "Free delivery in the Philippines", and can be closed. The header has only Menu, the logo and Bag; the menu is a full page with the six names, the bottle beside them, and links to Story, By note, Journal and Sample set. The page you are on stands on a small wave in the menu and the footer, and choosing it again goes back to its top. When you scroll, the name in the logo fades and its stamp glides to the middle. The footer is a band of the carved cap, then black with the white logo and every link. All four are parts in `src/components`.

### Perfume page

One layout for all six. Pictures on the left, the buying column on the right, which stays in view while the pictures scroll. On a phone the picture comes first and the Add to bag button stays at the bottom of the screen.

1. **Pictures:** two photos of the perfume with what it is made of, wide and from above, and two plain studio photos, in low sun and open. Phones show the portrait photo first. No page has more than two photos with props, so it stays calm.
2. **Buying column:** name, one line of story, ₱5,900, 50 ml, Add to bag, delivery line, the gift price, and a link to try it in the sample set.
3. **When to wear it, and the notes:** the bottle is a sundial. Scrolling moves the sun, and its shadow points at the hour. It waits at the perfume's own hour with "Put it on now" and the visitor's own time beside it; then the three notes follow as the day goes on. After dark a full moon throws the shadow, twelve hours from the sun. The film has one sharp picture for every 7.5 minutes; phones get every second one. With less motion it is one picture with all the words under it. The hours are in `src/data/hours.ts`.
4. **The label:** up close on the bottle, with its paper and raised ink, and a line on what the pattern stands for. Scrolling takes the light from one side to the other. A link leads to all six labels in the journal.
5. **Next perfume:** the other five in a row, so nobody reaches a dead end.

### Sample set

- One fixed set: a 2 ml vial of each of the six perfumes, shown in its own open box. Nothing to choose.
- ₱1,450, one press to buy. The bag and the order say "One of each, 2 ml".
- The six names and their notes are listed beside the picture and lead to the perfume pages.

### Gift option

- One switch in the bag: "Make it a gift, ₱250".
- It adds waved wrapping paper and a card with a message of up to 120 characters, shown on a small picture of the card as it is typed.
- One gift per order.

### Journal

Three short stories. Every fact is checked against a source and linked.

| Story | Picture |
|---|---|
| Why ylang-ylang is picked early | Ylang Sunrise in still water at sunrise |
| Elemi, the resin from the Philippines | Elemi with resin, bark and pink pepper |
| From a wave to a bottle cap | The cap up close, and the six label patterns |

Stories are in `src/data/journal.ts`, not a content system.

### Checkout

- One page, no account, bag always visible.
- **"Fill in sample details"** button, so a visitor can finish in seconds without typing real information.
- **Test payment:** a clearly marked step with "Pay" and "Decline" buttons. No outside service, keys or test card numbers. A real provider such as PayMongo can replace it later behind the same interface.
- Free delivery in the Philippines, to keep the total simple.
- Every page says in the footer that nothing is for sale. Checkout says it at the top.

### Motion

The waves behave as on the first home page mockup and appear on paper-coloured sections only. Everything else fades in 150 to 500 ms. The menu and the logo finish in about half a second.

Two effects are the same on every page and play once: photos open from a wave-shaped edge, and words rise a little. Parts in a row arrive one after the other. A new page fades in, and going back shows it as it was left. `src/components/PageMotion.tsx` does this for everything marked `data-reveal`.

Some effects follow the scrollbar: on the home page the first screen’s words leave before the bottle, the notes darken one by one and the sample vials fill. Journal photos move a little slower than the page, and every page uncovers the footer.

Native scrolling, no popups. Checkout and the order page are still. People who ask their device for less motion get still waves and instant changes.

### Design system

- **Colour:** paper `#F3F1EC`, ink `#191615`, grey `#6D6660`, line `#DCD8D1` and white `#FFFFFF`. Each note has one colour, used only when it is pointed at or chosen.
- **Spelling:** American on the website.
- **Type:** Jost, self-hosted. It has no peso sign, so ₱ comes from Hanken Grotesk.
- **Pictures:** all rendered by us. The source is in `design/`, with a guide.

## 5. How it is built

| Layer | Choice | Why |
|---|---|---|
| Framework | Next.js 16.5+, React 19.3, TypeScript | Already in place |
| Perfumes and journal | Typed files in the project | Pages load instantly and keep working when the free database is asleep |
| Orders | Neon Postgres with Prisma | Already in place. Only checkout and the order page use it |
| Bag | Zustand, kept in the browser | Already in place |
| Styles | CSS modules and one small set of shared values | Replaces the 2,917-line stylesheet |
| Waves | `src/lib/waves.ts`, WebGL without a library | Nothing extra to download |
| Tests | Node's test runner, plus Playwright for buying in a real browser | The first is in place |

Next.js docs bundled in this repo come first, as `AGENTS.md` requires.

**Online:** `main` on Vercel, with a preview for each pull request. One Neon database for the live site and one for testing.

## 6. How an order stays correct

1. **The browser is never trusted.** It sends product, choices and quantity. The server looks up prices and limits.
2. **Money is whole centavos**, never decimals.
3. **An order is marked paid only by the server**, after the payment step.
4. **Pressing Pay twice makes one order.**
5. **The order keeps its own copy** of names, prices and gift message.
6. **Order pages need a private link** and are hidden from search engines.
7. **Name, email and address are checked but never saved.** This is a demo, so there is no reason to keep them.

**Data:** `shop_orders` (token, key, status, total, gift, message, date) and `shop_order_items` (product, name, price, quantity). The old shop's tables (`Product` with 8 rows, `Order` and `OrderItem`, both empty) are still there but nothing uses them. Removing them deletes data, so it needs your go-ahead.

## 7. Quality targets

| Area | Target |
|---|---|
| Main content visible (LCP) | 2.5 s or less on a mid-range phone |
| Response to a tap (INP) | 200 ms or less |
| Layout shift (CLS) | 0.1 or less |
| First picture | 200 KB or less on a phone |
| Whole home page | 1.5 MB or less on first load |
| Accessibility | WCAG 2.2 AA, with the full purchase possible by keyboard |

Checked on every pull request: prices and order rules, a full purchase in a browser, the same purchase by keyboard only, the sample set, less motion, accessibility and dependency warnings.

## 8. Build order

| Phase | What gets made | Done when |
|---|---|---|
| **0. Safe ground** | Upgrades, critical fixes, first tests | Done |
| **1. Brand and home page** | Name, logo, bottle, pictures, home page mockup | Done. Home page approved on 2026-12-31: `docs/mockup/home/home.html` |
| **2. Key mockups** | **a.** Perfume page and **d.** journal story: built directly in the approved style, now on the real site. **b.** Sample set and gift message. **c.** Checkout and order page | Done. Approved 2027-01-01 |
| **3. Real pages** | Shared styles, perfume data, home, perfume pages, journal, bag. Old brands and photos removed | Built 2026-12-31. Perfume pages approved 2027-01-01. The three stories need changes |
| **4. Buying** | Bag, sample set, gift, checkout, test payment, order page | Built 2027-01-01, waiting for your verdict. A visitor can buy from start to finish. Left: remove the old tables, and run a purchase in a browser on every pull request |
| **5. Polish** | Speed, phones, accessibility, sharing pictures, not-found page | All section 7 targets are met |
| **6. Launch** | Online, `/about-this-project`, README with pictures | A link you can send to a client |

### What the case study must show a client

- The problem, the result and one minute of the site being used
- The brand made from nothing: name, logo, bottle, pictures
- Measured speed and accessibility scores
- What can be changed for their shop, and how to get in touch

## 9. Risks

| Risk | Response |
|---|---|
| Plain looks empty | Strong pictures, large lettering, one clear action per section |
| Rendered bottles look artificial | Settled in phase 1. The case study says openly that they are renders |
| A visitor thinks the shop is real | Clear notice in the footer and at checkout, and no personal details kept |
| The free database is slow to wake | Only checkout needs it, and it shows a progress message |
| The project never ends | Anything not listed here goes to section 11 |

## 10. Needed from you

1. What to change in the three stories.
2. Your verdict on the sharper sundial films and on the real checkout.
3. Your go-ahead to remove the old shop's tables from the database.
4. A pull request from `feat/karlisle-site`. `staging` is only on this computer, so it has to go to GitHub first.
5. How clients should contact you, for the case study page.
6. A look at the site on your own phone in phase 5.

## 11. Later, only if a client wants it for real

Not part of this project: accounts, admin, live payments, stock holding, order emails, engraving, reviews and search. Real payments would go through PayMongo (GCash, Maya, QR Ph and cards), where only a verified message from PayMongo marks an order as paid.

### Running costs, from official pages on 2026-12-26

| Service | Portfolio | Client store |
|---|---|---|
| Vercel | Hobby, $0. Its [terms](https://vercel.com/legal/terms) allow personal or non-commercial use only | Pro, [$20 a month](https://vercel.com/pricing) |
| Neon | [Free](https://neon.com/pricing): 1 GB per project, sleeps after 5 minutes | Launch: pay for usage, no minimum |
| Resend | [Free](https://resend.com/pricing): 3,000 emails a month, 100 a day | Pro, $20 a month if needed |
| PayMongo | Test keys | [Per sale](https://www.paymongo.com/pricing), before VAT: GCash 2.23%, Maya 1.79%, QR Ph 1.34%, local cards 3.125% + ₱13.39 |

Domain cost is not included.

### Before a client sells for real in the Philippines

These are the client's responsibility, and they should confirm them with a professional:

- **FDA:** perfume is handled as a cosmetic. Selling needs a product notification and a License to Operate ([FDA](https://www.fda.gov.ph/?p=3908), [summary](https://ndvlaw.com/how-to-apply-for-a-cosmetic-product-notification-in-the-philippines/?amp=1)).
- **Internet Transactions Act:** [RA 11967](https://lawphil.net/statutes/repacts/ra2023/ra_11967_2023.html) covers online sellers.
- **Data Privacy Act:** the [National Privacy Commission](https://privacy.gov.ph/?p=13042) expects online sellers to protect customer data. Qualifying breaches must be reported within 72 hours.
