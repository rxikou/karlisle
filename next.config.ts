import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    // The photos have soft shadows on plain paper. Lower qualities show bands and blocks there.
    qualities: [90],
  },
  // Nobody should end at "not found" by shortening an address. The six perfumes are on the home page
  redirects: async () => [{ source: "/perfumes", destination: "/", permanent: false }],
  // Files in "public" are checked again on every visit by default. A film has about 100 of them
  headers: async () => [
    {
      source: "/film/:path*",
      headers: [{ key: "Cache-Control", value: "public, max-age=86400, stale-while-revalidate=2592000" }],
    },
  ],
};

export default nextConfig;
