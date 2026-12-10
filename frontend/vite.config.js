import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { VitePWA } from "vite-plugin-pwa";

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: "prompt",
      includeAssets: ["favicon.ico", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-icon.png"],
      manifest: {
        name: "Nanu Mobile Repairing",
        short_name: "Nanu Mobile Repairing",
        description: "Single-shop mobile repair management and customer service system.",
        start_url: "/",
        scope: "/",
        display: "standalone",
        background_color: "#FFF8EB",
        theme_color: "#F5B82E",
        icons: [
          {
            src: "/icons/icon-192.png",
            sizes: "192x192",
            type: "image/png",
          },
          {
            src: "/icons/icon-512.png",
            sizes: "512x512",
            type: "image/png",
          },
          {
            src: "/icons/maskable-icon.png",
            sizes: "512x512",
            type: "image/png",
            purpose: "maskable",
          },
        ],
      },
      workbox: {
        globPatterns: ["**/*.{js,css,html,ico,png,webp,svg,woff2}"],
        navigateFallback: "/index.html",
        // Online-first strategy (PRD 17.3): never cache authenticated customer/financial API responses
        runtimeCaching: [],
      },
    }),
  ],
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/tests/setup.js",
  },
});
