import { expect } from '@playwright/test';
import { walkTest } from '../helpers.ts';
import { legs } from './route.ts';
import { steer } from './steer.ts';

// Each leg teleports to where the previous one ended, then walks every metre by key input.
for (const leg of legs) {
  walkTest(`leg ${leg.name}`, async ({ page }) => {
    // Twice the default walking speed, set through the viewer's own slider, to keep the run short.
    await page.locator('#set-speed').evaluate((el: HTMLInputElement) => {
      el.value = '2';
      el.dispatchEvent(new Event('input', { bubbles: true }));
    });
    const [start, ...rest] = leg.points;
    await page.evaluate(([x, y, z]) => window.__walk.setPose(x, z, -y, 270), start!);
    for (const point of rest) {
      const at = await steer(page, point);
      const where = `walking to (${point.join(', ')}), got to (${at.x.toFixed(2)}, ${at.y.toFixed(2)}, ${at.z.toFixed(2)})`;
      expect(at.stalled, `stuck ${where}`).toBe(false);
      expect(Math.abs(at.z - point[2]), `floor height ${where}`).toBeLessThan(0.2);
      expect(await page.evaluate(() => window.__walk.grounded), `airborne ${where}`).toBe(true);
    }
    expect(await page.evaluate(() => window.__walk.recoveries)).toBe(0);
  });
}
