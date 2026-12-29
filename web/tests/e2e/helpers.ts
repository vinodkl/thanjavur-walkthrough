import { expect, test as base, type Page } from '@playwright/test';
import type { WalkHooks } from '../../src/dev.ts';

declare global {
  interface Window { __walk: WalkHooks }
}

export const shots = 'tests/screenshots';
export const position = (page: Page) => page.evaluate(() => window.__walk.position);
export const settled = (page: Page) => page.waitForFunction(() => !window.__walk.moving);
export const setPose = (page: Page, x: number, y: number, z: number, heading: number, pitch = 0) =>
  page.evaluate((a) => window.__walk.setPose(...a), [x, y, z, heading, pitch] as const);

/** Repeated wheel events, as a sustained two-finger swipe produces them. */
export async function swipe(page: Page, deltaY: number, events: number) {
  for (let i = 0; i < events; i++) {
    await page.mouse.wheel(0, deltaY);
    await page.waitForTimeout(16);
  }
  await settled(page);
}

export function collectErrors(page: Page): string[] {
  const errors: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error' || m.type() === 'warning') errors.push(`${m.type()}: ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  return errors;
}

export async function begin(page: Page, screenshot = false) {
  await page.goto('/');
  const webgl = await page.evaluate(() => {
    const gl = document.createElement('canvas').getContext('webgl2');
    if (!gl) return null;
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    return String(info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  });
  expect(webgl, 'WebGL2 is not available in this headless browser, so the walk cannot be tested').not.toBeNull();
  await expect(page.locator('#begin')).toHaveText('Begin');
  if (screenshot) await page.screenshot({ path: `${shots}/01-start.png` });
  await page.locator('#begin').click();
  await page.mouse.move(720, 450);
  return webgl!;
}

/** A test that starts inside the walk and fails on any console error or warning. */
export const walkTest = base.extend<{ renderer: string; startShot: boolean }>({
  startShot: [false, { option: true }],
  renderer: [
    async ({ page, startShot }, use) => {
      const errors = collectErrors(page);
      await use(await begin(page, startShot));
      expect(errors).toEqual([]);
    },
    { auto: true },
  ],
});
