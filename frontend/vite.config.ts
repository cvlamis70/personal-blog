import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";

const here = (path: string) => fileURLToPath(new URL(path, import.meta.url));

// The build is written straight into Django's static folder with fixed file
// names, so templates can load it with {% static 'frontend/main.js' %} and no
// backend/settings changes are needed.
export default defineConfig({
  plugins: [react()],
  base: "/static/frontend/",
  publicDir: false,
  build: {
    outDir: here("../static/frontend"),
    emptyOutDir: true,
    cssCodeSplit: false,
    sourcemap: true,
    rolldownOptions: {
      input: { main: here("./src/main.tsx") },
      output: {
        entryFileNames: "[name].js",
        chunkFileNames: "chunks/[name]-[hash].js",
        assetFileNames: (asset) =>
          asset.names.some((n) => n.endsWith(".css")) ? "main.css" : "assets/[name]-[hash][extname]",
      },
    },
  },
});
