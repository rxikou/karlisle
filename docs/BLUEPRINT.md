# François Grégoire: revamp blueprint

Status: draft for approval. Written 2026-12-26. Nothing in the application has been changed yet.

## 1. The idea in one paragraph

François Grégoire becomes an original perfume house with its own line. Visitors browse it the way a perfumer works: at the **perfumer's organ**, a curved wall of ingredient vials. They pick notes, and the perfumes built from those notes come forward. Opening a perfume floods the page with that scent's own colour and light. Everything after that moment is quiet, fast and trustworthy, because that is where people buy.

### Decisions already made

| Topic | Decision |
|---|---|
| Brand | Original house. No resold brands, no borrowed photos |
| Signature navigation | Perfumer's organ, plus a normal menu, search and keyboard access |
| Mood | Scent as colour: neutral base, each perfume owns a palette |
| Commerce | Client-ready on our own stack: Next.js, Neon, test-mode payments, admin |
| Imagery | One 3D bottle design that we build |
| Motion | Two big moments, quiet everywhere else |
| Version 1 extras | Discovery set, engraving and gifting, accounts, journal |
| Git | Create `staging` from `main`, then work on feature branches |

### Proposed: a Paris and Manila house

The current site already says "Paris & Manila". I suggest making that the story. Manila elemi, ylang-ylang, sampaguita, calamansi and Philippine tobacco are real materials with a real link to the place. It gives the brand something to say beyond "luxury".

Working names for a line of ten. All need a trademark check before public use, and so does "François Grégoire" itself.

| Perfume | Character | Main notes | Colour |
|---|---|---|---|
| Première Pluie | Rain on warm stone | calamansi leaf, petrichor, vetiver | slate green |
| Sampaguita Minuit | White flowers after dark | sampaguita, black tea, musk | midnight blue |
| Élémi | Resin and light | Manila elemi, pink pepper, incense | pale gold |
| Ilocos | Curing barn at dusk | tobacco leaf, rum, vanilla | tobacco amber |
| Ylang Solaire | Skin, salt, sun | ylang-ylang, coconut, sea salt | saffron |
| Encre | A letter being written | ink accord, iris, cedar | violet black |
| Verre Noir | Lacquer and leather | black pepper, leather, labdanum | oxblood |
| Dalandan | Peel under a fingernail | green orange, petitgrain, neroli | burnt orange |
| Abaca | Clean woven fibre | hay, ambrette, linen | ecru |
| Quai de Nuit | Platform, violet, steel | violet leaf, metal accord, suede | steel rose |

## 2. What the references teach us

| Reference | What is verified | What we take from it |
|---|---|---|
| [Cartier, Into the Wild](https://www.awwwards.com/sites/cartier-into-the-wild-1), Immersive Garden | Awwwards nominee, 26 Nov 2026. Three.js and GLSL. Lists "Drag Reveal", "Click Transition" and "Cursor Motion" as separate elements | Build each interaction as its own named, testable piece |
| [Emotion Agency](https://tympanus.net/codrops/2026/12/18/emotion-agency/), Codrops | Draggable curved wall of 48 glass panels on desktop | Closest technical relative of our organ |
| [197 Historias Ilustradas](https://tympanus.net/codrops/2026/12/21/197-historias-ilustradas/), Codrops | The team tried a curved WebGL grid and dropped it | Prototype the organ first, with a real go or no-go decision |
| [BlackPepper, Comme des Garçons](https://www.awwwards.com/sites/blackpepper), 84.Paris | Site of the Day, 21 Jan 2017. Creativity scored 7.7, usability 6.17 | One perfume can own a whole world, but usability is where such sites lose points |
| [Amaffi](https://videinfra.com/work/amaffi), Vide Infra | "Aroma wizard" by aroma, ingredient and occasion | Offer a guided route beside the visual one |
| [Abel](https://abelfragrance.com/), Studio Almond | [Honorable Mention, 3 Jul 2025](https://www.awwwards.com/sites/abel-fragrance). Scent families in the menu, a quiz and a trial kit | Plain scent-family links belong in the normal menu |
| [Le Labo](https://www.lelabofragrances.com/) | Personalised label step, 3 x 7 ml discovery set, refills | Make personalising part of buying |
| [Diptyque](https://www.diptyqueparis.com/) | Build-your-own set of five. One-line story on each card | Discovery set builder, one-line taglines |
| [Byredo](https://www.byredo.com/) | Gift finder, samples and wrapping listed as services | Treat gifting as a route, not a checkbox |

**The opening for us:** of the four storefronts I could read (Byredo, Le Labo, Diptyque, Abel), only Abel puts scent families in its menu. I saw no visual way to browse by ingredient on any of them.

Not reviewed: Aesop, Officine Universelle Buly, Perfumer H and Fueguia 1833 blocked or failed to load. The pages were read as text, so judge their motion yourself by opening the links.

## 3. Where the project stands today

Type checking passes. Lint has 1 error and 19 warnings. There are no automated tests.

### Must fix before anything is public

**Phase 0 status, 2026-12-26:** 1, 2, 4, 5 and 6 are fixed. For 3, orders are now saved as `PENDING_PAYMENT`; saving the payment method needs a database change and moves to phase 4. For 7, the photos go when our own perfumes replace them in phase 3. Builds no longer need the database.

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
| `/` | Opens on the organ, then three perfumes, the house story and the discovery set |
| `/organ` | Full organ. Selected notes live in the address, e.g. `?notes=iris,smoke` |
| `/perfumes` | Plain grid with family, note and price filters |
| `/perfumes/[slug]` | Colour-flooded perfume page |
| `/discovery-set` | Choose five vials |
| `/journal`, `/journal/[slug]` | Ingredient and perfumer stories |
| `/maison` | The house, craft and contact |
| `/bag`, `/checkout`, `/order/[token]` | Quiet buying path |
| `/account` | Orders, addresses, scent shelf |
| `/admin` | Client's back office |
| `/legal/*` | Privacy, terms, returns, shipping |

The header is always readable text: Perfumes, Discovery set, Journal, Maison, Search, Bag. A small vial button opens the organ from any page.

### Big moment 1: the perfumer's organ

- Three curved tiers hold about 36 vials: top, heart and base notes.
- Drag, swipe or use arrow keys to turn it. Movement is damped so it settles softly.
- Pick up to three notes. Vials glow, and matching perfumes rise in ranked order.
- **It never shows an empty result.** Notes that cannot combine with your choice dim, and close matches are ranked below exact ones.
- The real controls are ordinary buttons in the page. The 3D wall is drawn over them, so keyboards, screen readers and search engines get the same feature.
- On phones, one tier shows at a time.

### Big moment 2: vial to perfume

- The chosen vial becomes the bottle while its colour floods the page.
- One system owns each transition. Either the 3D stage or the browser's View Transitions moves an object, never both.
- View Transitions are still marked experimental in Next.js, so the site must work fully without them.

### Everywhere else

- Movement lasts 150 to 400 ms and only explains what changed.
- Native scrolling. No scroll hijacking and no smooth-scroll library.
- Checkout is nearly still. No popups. Newsletter sign-up sits in the footer.

### Three levels of visual quality

| Level | Who gets it | What they see |
|---|---|---|
| Full | Capable desktops | Glass, refraction, live light |
| Light | Most phones | Simpler glass, lower resolution |
| Still | Reduced motion, no WebGL, data saver | Rendered images with soft fades |

### Design system

- **Colour:** neutral paper and ink. Each perfume stores four colours: background, text, liquid, glow. An automated test checks text contrast at 4.5:1 or better.
- **Type:** one high-contrast serif for names, one quiet sans for prices and forms, both self-hosted. You choose from three pairings in phase 1.
- **Bottle:** one model with replaceable liquid, label and engraving. Card images, social images and email images are rendered from the same model, so everything matches and grids need no live 3D.

## 5. Infrastructure

```mermaid
flowchart LR
  V[Visitor] --> N[Next.js on Vercel]
  N --> D[(Neon Postgres)]
  N --> P[PayMongo page]
  P -->|signed webhook| N
  N --> E[Resend email]
  A[Client admin] --> N
```

| Layer | Choice | Why |
|---|---|---|
| Framework | Next.js 16.5+, React 19.3, TypeScript | Already in place. Upgrade closes the advisories |
| Runtime | Current Node LTS | The project runs on Node 20 today |
| Data | Neon with Prisma 7 | Already in place. Major upgrade from 5.22 done early, while there is little to break |
| 3D | Three.js with React Three Fiber | Its supported React range covers 19.3 |
| Animation | CSS first, GSAP for the two big moments | [GSAP is free for commercial use](https://gsap.com/licensing/) |
| Sign-in | Better Auth | Accounts and admin roles in our own database |
| Validation | Zod | Same rules in the form and on the server |
| Payments | PayMongo behind a swappable interface | GCash, Maya, QR Ph and cards. A client can switch provider |
| Email | Resend | Free tier covers a demo |

Exact library setup will be checked against current documentation when each piece is built. The Next.js docs bundled in this repo come first, as `AGENTS.md` requires.

### Environments

| Environment | Branch | Database | Payments |
|---|---|---|---|
| Local | feature branch | Neon dev branch | Test |
| Preview | pull request | Neon branch per preview | Test |
| Staging | `staging` | Neon staging branch | Test |
| Production | `main` | Neon main branch | Test for the portfolio, live for a client |

### Running costs, from official pages on 2026-12-26

| Service | Portfolio | Client store |
|---|---|---|
| Vercel | Hobby, $0. Its [terms](https://vercel.com/legal/terms) allow personal or non-commercial use only | Pro, [$20 a month](https://vercel.com/pricing) |
| Neon | [Free](https://neon.com/pricing): 1 GB per project, sleeps after 5 minutes | Launch: pay for usage, no minimum |
| Resend | [Free](https://resend.com/pricing): 3,000 emails a month, 100 a day | Pro, $20 a month if needed |
| PayMongo | Test keys | [Per sale](https://www.paymongo.com/pricing), before VAT: GCash 2.23%, Maya 1.79%, QR Ph 1.34%, local cards 3.125% + ₱13.39 |

Domain cost is not included.

## 6. Integrity: how an order stays correct

```mermaid
flowchart LR
  B[Bag] --> R[Server reprices]
  R --> H[Stock held]
  H --> W[Awaiting payment]
  W -->|webhook verified| K[Paid]
  W -->|time runs out| X[Expired]
  X --> S[Stock released]
  K --> F[Packed, shipped]
```

1. **The browser is never trusted.** It sends product, size and quantity. The server looks up prices and limits.
2. **Money is whole centavos**, never decimals.
3. **Only a verified webhook marks an order as paid.** Returning from the payment page does not.
4. **Every webhook is recorded once**, so a repeat delivery changes nothing.
5. **Stock is held in one database transaction**, so two people cannot buy the last bottle.
6. **A payment that arrives after the hold expires** either takes stock again or is flagged for refund. It is never lost silently.
7. **Orders keep their own copy** of name, size, price, engraving and gift message, so later edits never rewrite history.
8. **Order pages need a private token or a signed-in owner**, and are hidden from search engines.
9. **Every admin change is logged** with who, what and when.

### Data model

- **Catalogue:** Perfume, Variant (size, price, stock), Note, PerfumeNote (tier), Palette, Media
- **Orders:** Order, OrderItem, Personalisation, Address, OrderEvent, StockHold
- **Payments:** Payment, WebhookEvent
- **People:** User, Session, ScentShelf, Subscriber
- **Content and control:** JournalPost, SiteSetting, AuditLog

### Security and privacy

- Admin role checked inside every action, with two-step sign-in for admins
- Rate limits on checkout, sign-in and newsletter
- Content Security Policy and standard security headers
- Automated dependency alerts, with a build that fails on critical advisories
- Card details stay on PayMongo's page and never touch our server
- Collect only what delivery needs, with a stated retention period and a deletion route

### Before a client sells for real in the Philippines

These are the client's responsibility, and they should confirm them with a professional:

- **FDA:** perfume is handled as a cosmetic. Selling needs a product notification and a License to Operate ([FDA](https://www.fda.gov.ph/?p=3908), [summary](https://ndvlaw.com/how-to-apply-for-a-cosmetic-product-notification-in-the-philippines/?amp=1)).
- **Internet Transactions Act:** [RA 11967](https://lawphil.net/statutes/repacts/ra2023/ra_11967_2023.html) covers online sellers.
- **Data Privacy Act:** the [National Privacy Commission](https://privacy.gov.ph/?p=13042) expects online sellers to protect customer data. Qualifying breaches must be reported within 72 hours.

The portfolio version will carry a clear "concept store, nothing is sold" notice.

## 7. Quality targets

| Area | Target |
|---|---|
| Main content visible (LCP) | 2.5 s or less on a mid-range phone |
| Response to a tap (INP) | 200 ms or less |
| Layout shift (CLS) | 0.1 or less |
| 3D code | Loads after first paint, 300 KB compressed or less |
| Bottle model | 500 KB or less, textures 1 MB or less |
| Organ frame rate | 60 on desktop, at least 30 on a mid-range Android |
| Accessibility | WCAG 2.2 AA, with the full purchase possible by keyboard |

Checks that run on every pull request, in parallel:

- **Unit:** money, order states, palette contrast
- **Database:** two shoppers buying the last bottle, repeated webhooks, late payments
- **Browser:** full purchase, keyboard-only organ, reduced motion
- **Audits:** accessibility, performance budget, dependency advisories

## 8. Build order

Each phase uses its own feature branches from `staging`. You review and open every pull request.

| Phase | What gets built | Done when |
|---|---|---|
| **0. Safe ground** | `staging` branch, existing work committed in small steps, upgrades, critical fixes, automated checks | Builds pass even when the database is asleep, and no critical advisories remain |
| **1. Brand** | Story, ten perfumes, palettes, type, logo, page sketches | You approve one style page |
| **2. Organ prototype** | Rough organ and bottle on a hidden page | It meets the frame-rate target on your own phone. Otherwise we simplify here |
| **3. Storefront** | Design system, new catalogue data, home, perfumes, perfume page, final organ | You can browse everything, with or without 3D |
| **4. Commerce** | Bag, stock, checkout, test payments, emails, order page | Every rule in section 6 that applies to orders has a passing test |
| **5. Admin and accounts** | Products, stock, orders, content, sign-in, scent shelf | A non-developer can add a perfume and ship an order |
| **6. House services** | Discovery set, engraving, gifting, journal | Each can be bought or published end to end |
| **7. Hardening** | Speed, accessibility, security review, restore drill, legal pages | All section 7 targets are met |
| **8. Launch** | Deployment, portfolio case study, client handover kit | Live link, case study and setup guide are ready |

The organ comes before the storefront on purpose. It is the riskiest idea, and changing course is cheapest before other pages depend on it.

### Client handover kit

- One brand settings file: name, logo, type, currency, menu
- Perfumes, palettes, journal and prices edited in admin
- Replaceable bottle model with a written size and format guide
- Setup guide for keys, domain, payments and email, plus a launch checklist

## 9. Risks

| Risk | Response |
|---|---|
| The organ is slow on phones | Phase 2 test on real devices, three quality levels |
| Beautiful but confusing | Normal menu always present, five people try to buy before launch |
| 3D glass looks cheap | Settle the bottle in phase 2, use rendered images where live glass falls short |
| Experimental View Transitions change | Used as an extra only |
| Version 1 grows too large | Phase 6 can move after launch without blocking a sale |
| A name is already taken | Trademark search in phase 1, before the logo |

## 10. Needed from you

1. Approve or change the Paris and Manila story and the ten working names.
2. Say whether "François Grégoire" stays as the house name.
3. Name the phone you will test on.
4. Create a PayMongo account for test keys, before phase 4.
5. Decide whether the GitHub repo, which is public today, stays public once it becomes client-ready.
