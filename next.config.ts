import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    // The photos have soft shadows on plain paper. Lower qualities show bands and blocks there.
    qualities: [90],
  },
};

export default nextConfig;
