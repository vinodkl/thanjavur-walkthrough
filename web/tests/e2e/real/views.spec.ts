import { readFileSync } from 'node:fs';
import { walkTest } from '../helpers.ts';

const shots = 'tests/screenshots/real';
const tour = JSON.parse(readFileSync(new URL('../../../public/data/tour.json', import.meta.url), 'utf8')) as { stops: { id: string }[] };

/** Extra views, three.js [x, y, z, compass heading, pitch]. Compass: 0 = north, 90 = east. */
const extra: Record<string, [number, number, number, number, number]> = {
  'aerial': [250, 120, 190, 307, -26],
  'aerial-west': [-130, 75, 100, 52, -18],
  'spawn': [318, 0, -0.8, 270, 8],
  'porch-stair': [92, 0.45, 0, 270, 8],
  'nandi-face': [108.6, 0.45, -3, 79, 6],
  'great-hall-east': [64, 4.98, 0, 270, 4],
  'inner-hall': [15.6, 4.98, -3.5, 320, 8],
  'stair-foot': [14.7, 4.98, -0.2, 180, 20],
  'stair-upper': [13.07, 9.09, 5.9, 0, 25],
  'sanctum-up': [3.35, 4.98, 0, 270, 70],
  'sanctum-side': [-3.3, 4.98, -3.3, 135, 5],
  'lower-passage': [-8.15, 4.98, 6, 0, 2],
  'upper-passage': [-8.15, 13.2, 6, 0, 0],
  'side-stair': [27, 0, 27, 327, 8],
  'south-face': [2, 0, 48, 0, 30],
};

const groups: Record<string, string[]> = { a: [], b: [], c: [] };
[...tour.stops.map((s) => s.id), ...Object.keys(extra)].forEach((id, i) => groups['abc'[i % 3]!]!.push(id));

for (const [group, ids] of Object.entries(groups)) {
  walkTest(`screenshots ${group}`, async ({ page }) => {
    for (const id of ids) {
      const view = extra[id];
      if (view) await page.evaluate((v) => window.__walk.setPose(...v), view);
      else await page.evaluate((stop) => window.__walk.teleport(stop), id);
      // Views from the air must be taken before the visitor has fallen far.
      await page.waitForTimeout(id.startsWith('aerial') ? 30 : 700);
      await page.screenshot({ path: `${shots}/${id}.png` });
    }
  });
}
