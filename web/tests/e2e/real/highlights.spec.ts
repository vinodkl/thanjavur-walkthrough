/**
 * Every highlight can be seen and opened from a spot the visitor can actually reach: start at a
 * point the route test walks, walk to the viewing spot, look at the marker, click it.
 */
import { readFileSync } from 'node:fs';
import { expect, type Page } from '@playwright/test';
import { walkTest } from '../helpers.ts';
import { legs, type Point } from './route.ts';
import { steer } from './steer.ts';

const read = (path: string) => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const views = read('../../../../blender/highlight_views.json') as Record<string, Point>;
const { highlights } = read('../../../public/data/tour.json') as { highlights: { id: string; title: string; position: Point }[] };
const EYE = 1.65;
const onRoute = legs.flatMap((leg) => leg.points);

async function walkTo(page: Page, spot: Point): Promise<boolean> {
  const near = onRoute
    .filter((p) => Math.abs(p[2] - spot[2]) < 0.7)
    .sort((a, b) => Math.hypot(a[0] - spot[0], a[1] - spot[1]) - Math.hypot(b[0] - spot[0], b[1] - spot[1]));
  for (const [x, y, z] of near.slice(0, 8)) {
    await page.evaluate(([px, py, pz]) => window.__walk.setPose(px, pz, -py, 270), [x, y, z] as const);
    const at = await steer(page, spot);
    if (!at.stalled && Math.abs(at.z - spot[2]) < 0.2) return true;
  }
  return false;
}

const GROUPS = 4;
for (let g = 0; g < GROUPS; g++) {
  walkTest(`highlights can be seen and opened, group ${g + 1}`, async ({ page }) => {
    for (const h of highlights.filter((_, i) => i % GROUPS === g)) {
      const spot = views[h.id];
      expect(spot, `${h.id}: no viewing spot`).toBeTruthy();
      expect(await walkTo(page, spot!), `${h.id}: cannot walk to (${spot!.join(', ')})`).toBe(true);
      // Turn to face the marker from where the walk ended.
      await page.evaluate(([x, y, z, eye]) => {
        const p = window.__walk.position;
        const dx = x - p.x;
        const dz = -y - p.z;
        const heading = (Math.atan2(dx, -dz) * 180) / Math.PI;
        const pitch = (Math.atan2(z - p.y - eye, Math.hypot(dx, dz)) * 180) / Math.PI;
        window.__walk.setPose(p.x, p.y, p.z, heading, Math.max(-75, Math.min(75, pitch)));
      }, [...h.position, EYE] as const);
      const marker = page.locator(`.marker[data-id="${h.id}"]`);
      await expect.soft(marker, `${h.id}: marker not visible`).toBeVisible({ timeout: 3000 });
      if (!(await marker.isVisible())) continue;
      await marker.click({ timeout: 3000 });
      await expect(page.locator('#panel-title'), `${h.id}: did not open`).toHaveText(h.title);
      await page.locator('#panel-close').click();
      await expect(page.locator('#panel')).toBeHidden();
    }
  });
}
