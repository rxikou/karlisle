# François Grégoire — Haute Parfumerie & Niche Fragrances

> An editorial luxury e-commerce boutique for high-end niche perfumery, built with Next.js 16 (App Router), React 19, TypeScript, Zustand, and Neon Serverless PostgreSQL.

![Next.js](https://img.shields.io/badge/Next.js-16-black?style=flat-square&logo=next.js)
![React](https://img.shields.io/badge/React-19-blue?style=flat-square&logo=react)
![PostgreSQL](https://img.shields.io/badge/Neon-PostgreSQL-00E599?style=flat-square&logo=postgresql)
![Prisma](https://img.shields.io/badge/Prisma-ORM-2D3748?style=flat-square&logo=prisma)
![Zustand](https://img.shields.io/badge/Zustand-State-orange?style=flat-square)

---

## 🌟 Overview & Key Highlights

**François Grégoire** is designed to demonstrate an understanding of **high-end e-commerce web design**, luxury branding psychology, and modern full-stack web architecture:

1. **Complete E-Commerce Purchase Flow (No Dead Ends):**
   * **Homepage (`/`):** Paris atmospheric video hero, brand showcases, curated database masterpieces, and brand narrative.
   * **Full Catalog (`/catalog`):** Filter by perfume house (*Jean Paul Gaultier*, *Maison Margiela*, *Maison Francis Kurkdjian*).
   * **House Collections (`/catalog/[brand]`):** Editorial collection banners and house portfolios.
   * **Product Detail Page (`/product/[slug]`):** High-resolution presentation, bottle size picker, and an **Olfactory Scent Pyramid** (Top, Heart, and Base notes).
   * **Persistent Shopping Bag (`/cart`):** Real-time Zustand store with `localStorage` persistence, quantity modification, and luxury perks.
   * **Interactive Checkout (`/checkout`):** Includes a **"Fill Demo Data"** shortcut for reviewers, simulated payment options, and Server Action order processing.
   * **Order Confirmation Receipt (`/order-success/[orderId]`):** Real-time database record with itemized receipt, delivery estimates, and unique `#FG-XXXX` order codes.

2. **Full-Stack Neon Serverless PostgreSQL & Prisma:**
   * Products and orders are persisted in a live **Neon PostgreSQL** serverless database.
   * Fast server-side rendering (SSR) via React Server Components.
   * Zero external API cost or fragile local file dependencies on deployment.

3. **UX & Aesthetic Details:**
   * Dynamic cart item count badge in the header.
   * Smooth toast notification feedback on every "Add to Bag".
   * Mobile navigation drawer for small screens.
   * Standardized luxury pricing in Philippine Pesos (`₱`).

---

## 🛠️ Tech Stack

* **Frontend:** Next.js 16, React 19, TypeScript, Vanilla CSS design tokens.
* **State Management:** Zustand (with `persist` middleware).
* **Database & ORM:** Prisma ORM with Neon Serverless PostgreSQL.
* **Fonts:** *Roboto Mono*, *Oswald*, *League Gothic*.

---

## 🚀 Getting Started

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/rxikou/minimal-ecommerce-project.git
cd minimal-ecommerce-project
npm install
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory:

```env
DATABASE_URL="your-neon-or-postgres-connection-string"
```

### 3. Sync Database & Seed Data

```bash
npx prisma db push
npx prisma db seed
```

### 4. Run the Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 🚢 Deploying to Vercel

1. Push your code to GitHub.
2. Import the repository in [Vercel](https://vercel.com).
3. Under **Environment Variables**, add:
   * `DATABASE_URL`: Your Neon PostgreSQL connection string.
4. Set Build Command to: `npm run build`
5. Click **Deploy**!

---

## 📄 License

MIT License. Designed and developed as an e-commerce engineering showcase.
