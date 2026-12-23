/** @type {import('next').NextConfig} */

// Repository path on GitHub Pages: https://<user>.github.io/minecraftle/
const basePath = process.env.BASE_PATH ?? "/minecraftle";

const nextConfig = {
  output: "export",
  basePath,
  trailingSlash: true,
  reactStrictMode: true,
  env: { NEXT_PUBLIC_PUBLIC_DIR: basePath },
};

export default nextConfig;
