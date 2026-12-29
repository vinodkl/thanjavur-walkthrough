import { defineConfig } from '@playwright/test';

const PORT = 5199;

export default defineConfig({
  testDir: 'tests/e2e',
  timeout: 90_000,
  // Modest, because every test renders on the same GPU.
  workers: 3,
  fullyParallel: true,
  projects: [
    { name: 'functional', testMatch: 'walk.spec.ts' },
    // Starts only once the functional tests have passed, and runs alone.
    { name: 'framerate', testMatch: 'framerate.spec.ts', dependencies: ['functional'], workers: 1, fullyParallel: false },
  ],
  reporter: 'list',
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    viewport: { width: 1440, height: 900 },
    // Full Chromium in new headless mode, so WebGL can run on the real GPU.
    channel: 'chromium',
    launchOptions: { args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] },
  },
  webServer: {
    command: `node scripts/make-fixtures.ts tests/.fixtures && WALK_PUBLIC_DIR=tests/.fixtures npx vite --port ${PORT} --strictPort`,
    url: `http://127.0.0.1:${PORT}`,
    reuseExistingServer: false,
  },
});
