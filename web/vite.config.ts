import { defineConfig } from 'vite';

export default defineConfig({
  // Relative paths, so the build works from a sub-folder (GitHub Pages serves /<repository>/) as well as from the root.
  base: './',
  // 'mpa' makes a missing model or tour.json a real 404 instead of index.html.
  appType: 'mpa',
  // The browser test points this at its own fixtures so it never touches real assets.
  publicDir: process.env.WALK_PUBLIC_DIR ?? 'public',
  server: { host: '127.0.0.1' },
  preview: { host: '127.0.0.1' },
  build: { chunkSizeWarningLimit: 1200 },
  test: { include: ['tests/unit/**/*.test.ts'] },
} as import('vite').UserConfig);
