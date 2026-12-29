/** Tests against the real temple in web/public (the default config uses generated fixtures). */
import { defineConfig } from '@playwright/test';

const PORT = 5198;

export default defineConfig({
  testDir: '.',
  outputDir: '../../../test-results/real',
  timeout: 180_000,
  workers: 3,
  fullyParallel: true,
  projects: [
    { name: 'functional', testMatch: ['route.spec.ts', 'walls.spec.ts', 'views.spec.ts', 'highlights.spec.ts'] },
    // Run alone: npm run test:real:framerate
    { name: 'framerate', testMatch: 'fps.spec.ts', workers: 1, fullyParallel: false },
  ],
  reporter: 'list',
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    viewport: { width: 1440, height: 900 },
    channel: 'chromium',
    launchOptions: { args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] },
  },
  webServer: { command: `npx vite -c tests/e2e/real/vite.config.ts --port ${PORT} --strictPort`, cwd: '../../..', url: `http://127.0.0.1:${PORT}`, reuseExistingServer: false },
});
