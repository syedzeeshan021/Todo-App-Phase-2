/** @type {import('next').NextConfig} */
const nextConfig = {
  // Fix cross-origin warning - allow requests from local network IP
  allowedDevOrigins: ['localhost:3000', '172.21.176.1'],
};

module.exports = nextConfig;