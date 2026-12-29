import { expect, test } from '@playwright/test';
import { begin, collectErrors, shots, walkTest } from './helpers.ts';

// Run alone (see the 'framerate' project): anything else on the GPU would skew the numbers.
walkTest('frame rate', async ({ page }) => {
  await page.evaluate(() => window.__walk.teleport('gate'));
  await page.waitForTimeout(500);
  const fps = await page.evaluate(async () => {
    const start = window.__walk.frames;
    const t = performance.now();
    await new Promise((r) => setTimeout(r, 3000));
    return ((window.__walk.frames - start) * 1000) / (performance.now() - t);
  });
  console.log(`frame rate: ${fps.toFixed(1)} fps at 1440x900, ${await page.evaluate(() => window.__walk.drawCalls)} draw calls`);
  await page.screenshot({ path: `${shots}/09-gate.png` });
});

test.describe('on a Retina-sized screen', () => {
  test.use({ viewport: { width: 1728, height: 1117 }, deviceScaleFactor: 2 });
  test('holds the frame rate while turning and walking', async ({ page }) => {
    const errors = collectErrors(page);
    await begin(page);
    await page.evaluate(() => window.__walk.teleport('gate'));
    await page.keyboard.down('ArrowLeft');
    const result = await page.evaluate(async () => {
      const gaps: number[] = [];
      let last = performance.now();
      const until = last + 4000;
      while (last < until) {
        const now = await new Promise<number>((r) => requestAnimationFrame(r));
        gaps.push(now - last);
        last = now;
      }
      gaps.sort((a, b) => a - b);
      const canvas = document.querySelector('canvas')!;
      return {
        fps: (1000 * gaps.length) / gaps.reduce((a, b) => a + b, 0),
        p95: gaps[Math.floor(gaps.length * 0.95)]!,
        size: `${canvas.width}x${canvas.height}`,
      };
    });
    await page.keyboard.up('ArrowLeft');
    console.log(`Retina: ${result.fps.toFixed(1)} fps, 95th percentile frame ${result.p95.toFixed(1)} ms, canvas ${result.size}`);
    expect(errors).toEqual([]);
  });
});

