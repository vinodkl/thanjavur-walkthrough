import { expect, test } from '@playwright/test';
import { begin, collectErrors } from '../helpers.ts';

// 3024 x 1954 physical pixels (the viewer caps its own pixel ratio at 1.75).
test.use({ viewport: { width: 1512, height: 977 }, deviceScaleFactor: 2 });

test('frame rate on the real temple', async ({ page }) => {
  const errors = collectErrors(page);
  await begin(page);
  // Walking redraws the shadow map every 8 m, so it is measured separately from turning.
  for (const stop of ['walking:rajarajan', 'walking:vimana-exterior', 'outer-gate', 'keralantakan', 'nandi', 'mandapa', 'sanctum', 'karana-gallery', 'vimana-exterior', 'cloister']) {
    const walking = stop.startsWith('walking:');
    await page.evaluate((s) => window.__walk.teleport(s), stop.replace('walking:', ''));
    await page.waitForTimeout(800);
    const key = walking ? 'KeyW' : 'ArrowLeft';
    await page.keyboard.down(key);
    const r = await page.evaluate(async () => {
      const gaps: number[] = [];
      let calls = 0;
      let last = performance.now();
      const until = last + 4000;
      while (last < until) {
        const now = await new Promise<number>((done) => requestAnimationFrame(done));
        gaps.push(now - last);
        calls = Math.max(calls, window.__walk.drawCalls);
        last = now;
      }
      gaps.shift();
      gaps.sort((a, b) => a - b);
      const canvas = document.querySelector('canvas')!;
      return { fps: (1000 * gaps.length) / gaps.reduce((a, b) => a + b, 0), p95: gaps[Math.floor(gaps.length * 0.95)]!,
        worst: gaps.at(-1)!, calls, size: `${canvas.width}x${canvas.height}` };
    });
    await page.keyboard.up(key);
    console.log(`${stop.padEnd(24)} ${r.fps.toFixed(1)} fps, p95 ${r.p95.toFixed(1)} ms, worst ${r.worst.toFixed(1)} ms, up to ${r.calls} draw calls, canvas ${r.size}`);
  }
  expect(errors).toEqual([]);
});
