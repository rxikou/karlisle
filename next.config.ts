import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    // The photos have soft shadows on plain paper. Lower qualities show bands and blocks there.
    qualities: [90],
  },
  // Files in "public" are checked again on every visit by default. A film has about 50 of them
  headers: async () => [
    {
      source: "/film/:path*",
      headers: [{ key: "Cache-Control", value: "public, max-age=86400, stale-while-revalidate=2592000" }],
    },
  ],
};

export default nextConfig;
