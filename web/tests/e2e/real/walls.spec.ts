import { expect } from '@playwright/test';
import { walkTest } from '../helpers.ts';
import { walls } from './route.ts';
import { steer } from './steer.ts';

const GROUPS = 3;
for (let g = 0; g < GROUPS; g++) {
  walkTest(`walls block, group ${g + 1}`, async ({ page }) => {
    for (const wall of walls.filter((_, i) => i % GROUPS === g)) {
      const [x, y, z] = wall.from;
      const yaw = Math.atan2(-(wall.to[0] - x), wall.to[1] - y);
      await page.evaluate(([px, py, pz, heading]) => window.__walk.setPose(px, pz, -py, heading), [x, y, z, (-yaw * 180) / Math.PI] as const);
      const at = await steer(page, wall.to);
      const i = wall.axis === 'x' ? 0 : 1;
      const travel = Math.sign(wall.to[i] - wall.from[i]) || Math.sign(wall.to[0] - wall.from[0]);
      // Stopped against the face: more than a body radius minus slack short of it, and close to it.
      const gap = travel * (wall.limit - (wall.axis === 'x' ? at.x : at.y));
      expect.soft(at.stalled, `${wall.name}: walked through`).toBe(true);
      expect.soft(gap, `${wall.name}: gap to the face`).toBeGreaterThan(0.2);
      expect.soft(gap, `${wall.name}: gap to the face`).toBeLessThan(1.0);
    }
  });
}
