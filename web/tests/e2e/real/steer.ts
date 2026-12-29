/** Walks by holding keys, as a visitor would: turn with the arrows, walk with W (Shift to hurry). */
import type { Page } from '@playwright/test';
import type { Point } from './route.ts';

export interface Arrival { x: number; y: number; z: number; stalled: boolean }

export function steer(page: Page, to: Point): Promise<Arrival> {
  return page.evaluate(([x, y]) => new Promise<Arrival>((resolve) => {
    const held = new Set<string>();
    const hold = (code: string, on: boolean) => {
      if (on === held.has(code)) return;
      if (on) held.add(code);
      else held.delete(code);
      window.dispatchEvent(new KeyboardEvent(on ? 'keydown' : 'keyup', { code, bubbles: true, cancelable: true }));
    };
    let best = Infinity;
    let since = performance.now();
    const frame = (now: number) => {
      const w = window.__walk;
      const p = w.position;
      const dx = x - p.x;
      const dz = -y - p.z; // Blender north is three.js -Z
      const left = Math.hypot(dx, dz);
      if (left < best - 0.05) {
        best = left;
        since = now;
      }
      const error = Math.atan2(Math.sin(Math.atan2(-dx, -dz) - w.yaw), Math.cos(Math.atan2(-dx, -dz) - w.yaw));
      const stalled = now - since > 1500;
      if (left < 0.14 || stalled) {
        for (const code of [...held]) hold(code, false);
        resolve({ x: p.x, y: -p.z, z: p.y, stalled });
        return;
      }
      const aligned = Math.abs(error) < (left < 1 ? 0.12 : 0.06);
      if (!aligned) since = now; // turning on the spot is not being stuck
      hold('ArrowLeft', error > 0.015);
      hold('ArrowRight', error < -0.015);
      hold('KeyW', aligned);
      hold('ShiftLeft', aligned && left > 1.2);
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }), [to[0], to[1]] as const);
}
