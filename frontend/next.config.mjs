/** @type {import('next').NextConfig} */
const staticAssetCache = [
  {
    key: "Cache-Control",
    value: "public, max-age=2592000, stale-while-revalidate=86400",
  },
];

const nextConfig = {
  output: "standalone",
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "res.cloudinary.com",
      },
    ],
  },
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
        ],
      },
      { source: "/ediciones/:file(.*\\.webp)", headers: staticAssetCache },
      { source: "/modelos3D/:path*", headers: staticAssetCache },
      { source: "/photos/:path*", headers: staticAssetCache },
      { source: "/parque2DeFebrero/:path*", headers: staticAssetCache },
    ];
  },
};

export default nextConfig;
