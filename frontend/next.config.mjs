/** @type {import('next').NextConfig} */
const staticAssetCache = [
  {
    key: "Cache-Control",
    value: "public, max-age=2592000, stale-while-revalidate=86400",
  },
];

const nextConfig = {
  output: "standalone",
  async headers() {
    return [
      { source: "/ediciones/:file(.*\\.webp)", headers: staticAssetCache },
      { source: "/modelos3D/:path*", headers: staticAssetCache },
      { source: "/photos/:path*", headers: staticAssetCache },
      { source: "/parque2DeFebrero/:path*", headers: staticAssetCache },
      { source: "/fonts/:path*", headers: staticAssetCache },
    ];
  },
};

export default nextConfig;
