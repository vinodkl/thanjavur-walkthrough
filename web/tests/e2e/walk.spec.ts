import { expect, test, type Page } from '@playwright/test';
import { position, settled, setPose, shots, swipe, walkTest } from './helpers.ts';

// The first screenshot and the start screen belong to this test only, so parallel tests never share a file.
test.describe('arrival', () => {
  walkTest.use({ startShot: true });
  walkTest('shows the start screen, then the spawn view', async ({ page, renderer }) => {
    console.log('WebGL renderer:', renderer);
    await page.screenshot({ path: `${shots}/02-spawn.png` });
  });
});

walkTest('a two-finger swipe walks forward, and back', async ({ page }) => {
  const start = await position(page);
  await swipe(page, 40, 10);
  const moved = await position(page);
  expect(start.x - moved.x).toBeGreaterThan(1.5);
  expect(Math.abs(moved.z - start.z)).toBeLessThan(0.05);
  await swipe(page, -40, 5);
  expect((await position(page)).x).toBeGreaterThan(moved.x + 0.8);
});

walkTest('one violent flick cannot launch the visitor', async ({ page }) => {
  const start = await position(page);
  await page.mouse.wheel(0, 100_000);
  await settled(page);
  expect(start.x - (await position(page)).x).toBeLessThan(1);
});

walkTest('sideways swipe turns; drag looks without walking; neither navigates', async ({ page }) => {
  const start = await position(page);
  const yaw = () => page.evaluate(() => window.__walk.yaw);
  const before = await yaw();
  await page.mouse.wheel(120, 0);
  await settled(page);
  expect(await yaw()).toBeLessThan(before - 0.1);
  const turned = await yaw();
  await page.mouse.down();
  await page.mouse.move(900, 450, { steps: 8 });
  await page.mouse.up();
  expect(await yaw()).toBeGreaterThan(turned + 0.3);
  await settled(page);
  expect(await position(page)).toEqual(start);
  const prevented = await page.evaluate(() => {
    const e = new WheelEvent('wheel', { deltaX: -200, bubbles: true, cancelable: true });
    document.querySelector('#view')!.dispatchEvent(e);
    return e.defaultPrevented;
  });
  expect(prevented).toBe(true);
});

walkTest('pinch changes the field of view within limits, not the page zoom', async ({ page }) => {
  const fov = () => page.evaluate(() => window.__walk.fov);
  await page.keyboard.down('Control');
  for (let i = 0; i < 20; i++) await page.mouse.wheel(0, -100);
  await expect.poll(fov).toBe(38);
  for (let i = 0; i < 30; i++) await page.mouse.wheel(0, 100);
  await expect.poll(fov).toBe(80);
  await page.keyboard.up('Control');
  expect(await page.evaluate(() => [visualViewport!.scale, scrollX, scrollY])).toEqual([1, 0, 0]);
});

walkTest('a wall blocks', async ({ page }) => {
  await setPose(page, 11, 0, -8, 270);
  await swipe(page, 100, 60);
  const p = await position(page);
  expect(p.x).toBeGreaterThan(8.4 + 0.25);
  expect(p.x).toBeLessThan(9);
});

walkTest('the ramp raises the visitor onto the platform', async ({ page }) => {
  await setPose(page, 7, 0, 0, 270);
  await page.screenshot({ path: `${shots}/03-stair.png` });
  await swipe(page, 40, 45);
  const p = await position(page);
  expect(p.x).toBeLessThan(2);
  expect(p.y).toBeCloseTo(1.2, 1);
});

walkTest('keys walk too', async ({ page }) => {
  await setPose(page, 18, 0, 0, 270);
  await page.keyboard.down('KeyW');
  await page.waitForTimeout(500);
  await page.keyboard.up('KeyW');
  expect((await position(page)).x).toBeLessThan(17.3);
});

walkTest('clicking the ground strolls there; clicking a wall does not', async ({ page }) => {
  await setPose(page, 18, 0, 0, 270, -15);
  const start = await position(page);
  await page.mouse.click(720, 600);
  await page.waitForFunction((x) => window.__walk.position.x < x - 1, start.x);
  await settled(page);
  await setPose(page, 11, 0, -8, 270);
  await page.mouse.click(720, 450);
  expect(await page.evaluate(() => window.__walk.moving)).toBe(false);
});

walkTest('a stroll into an obstacle stops there', async ({ page }) => {
  await setPose(page, 11, 0, -8, 270);
  await page.evaluate(() => window.__walk.moveTo(5, 0, -8));
  await settled(page);
  expect((await position(page)).x).toBeGreaterThan(8.6);
});

walkTest('falling out of the world recovers', async ({ page }) => {
  await setPose(page, 28, 0, 0, 90);
  await swipe(page, 100, 60);
  await page.waitForFunction(() => window.__walk.recoveries > 0, null, { timeout: 15_000 });
  const p = await position(page);
  expect(p.x).toBeLessThan(30);
  expect(p.y).toBeCloseTo(0, 1);
});

walkTest('a highlight opens, renders text and safe links, and closes with Escape', async ({ page }) => {
  await page.evaluate(() => window.__walk.teleport('porch'));
  const marker = page.locator('.marker[data-id="fake-lintel"]');
  await expect(marker).toBeVisible();
  await page.screenshot({ path: `${shots}/04-porch.png` });
  await marker.click();
  await expect(page.locator('#panel')).toBeVisible();
  await expect(page.locator('#panel-title')).toHaveText('PLACEHOLDER Singing lintel');
  await expect(page.locator('#panel-status')).toHaveText('Debated');
  const link = page.locator('#panel-sources a').first();
  await expect(link).toHaveAttribute('target', '_blank');
  await expect(link).toHaveAttribute('href', 'https://example.com/placeholder');
  await page.screenshot({ path: `${shots}/05-panel.png` });
  await page.keyboard.press('Escape');
  await expect(page.locator('#panel')).toBeHidden();
  await expect(marker).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.locator('#panel')).toBeVisible();
  await page.locator('#panel-close').click();
});

walkTest('markers hide when something is in the way', async ({ page }) => {
  const marker = page.locator('.marker[data-id="fake-object"]');
  await page.evaluate(() => window.__walk.teleport('porch'));
  await expect(marker).toBeVisible();
  await setPose(page, -6, 0, -9, 180);
  await expect(marker).toBeHidden();
});

walkTest('the dark room is dim but the eye adapts', async ({ page }) => {
  await page.evaluate(() => window.__walk.teleport('chamber'));
  await expect.poll(() => page.evaluate(() => window.__walk.indoor)).toBeGreaterThan(0.9);
  await page.screenshot({ path: `${shots}/06-dark-room.png` });
  await setPose(page, -4, 1.2, 0, 90);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${shots}/07-doorway-from-inside.png` });
});

walkTest('the 1.2 m doorway lets the visitor through', async ({ page }) => {
  await setPose(page, 0, 1.2, 0.15, 270);
  await swipe(page, 40, 40);
  expect((await position(page)).x).toBeLessThan(-3);
});

walkTest('the guided tour walks when it can and jumps when it cannot', async ({ page }) => {
  await page.evaluate(() => window.__walk.teleport('gate'));
  await page.locator('#next').click();
  await page.waitForFunction(() => window.__walk.position.x < 9);
  const midway = await position(page);
  expect(midway.x).toBeGreaterThan(0.5); // still on the way, not teleported
  await settled(page);
  const p = await position(page);
  expect(p.x).toBeCloseTo(0, 0);
  expect(p.y).toBeCloseTo(1.2, 1);
  await expect(page.locator('#stop-title')).toHaveText('PLACEHOLDER Porch');

  await setPose(page, -13, 0, 0, 90); // behind the platform: no straight walk
  await page.locator('#prev').click();
  await expect(page.locator('#fade')).toHaveClass('on');
  await expect.poll(async () => (await position(page)).x).toBeCloseTo(13, 1);
});

walkTest('the map jumps to a stop and settings work', async ({ page }) => {
  await page.locator('#map .stop[data-id="chamber"]').click();
  await expect.poll(async () => (await position(page)).x).toBeCloseTo(-3.6, 1);
  await page.locator('#map .stop[data-id="gate"]').focus();
  await page.keyboard.press('Enter');
  await expect.poll(async () => (await position(page)).x).toBeCloseTo(13, 1);

  await page.locator('#settings-toggle').click();
  await page.locator('#set-invert').check();
  await page.screenshot({ path: `${shots}/08-settings.png` });
  await page.keyboard.press('Escape');
  await expect(page.locator('#settings')).toBeHidden();
  let p = await position(page);
  await page.mouse.move(720, 450);
  await swipe(page, 40, 5);
  expect((await position(page)).x).toBeGreaterThan(p.x + 0.5);
  p = await position(page);
  await page.locator('#settings-toggle').click();
  await page.locator('#set-invert').uncheck();
  await page.locator('#set-motion').check();
  await page.locator('#settings-toggle').click();
  await page.locator('#next').click();
  await expect.poll(async () => (await position(page)).x).toBeCloseTo(0, 1);
  await page.locator('#set-motion').evaluate((el) => (el as HTMLInputElement).click());
});

for (const [name, url, response, message] of [
  ['missing tour.json', '**/data/tour.json', { status: 404, body: '' }, 'data/tour.json: missing (HTTP 404)'],
  ['unparseable tour.json', '**/data/tour.json', { status: 200, body: '{ nope' }, 'data/tour.json: not valid JSON'],
  ['off-contract tour.json', '**/data/tour.json', { status: 200, body: '{"spawn":1}' }, 'tour.json: spawn must be an object'],
  ['missing temple.glb', '**/models/temple.glb', { status: 404, body: '' }, 'models/temple.glb: missing'],
  ['corrupt collision.glb', '**/models/collision.glb', { status: 200, body: 'not a model at all' }, 'models/collision.glb: not a binary glTF'],
] as const) {
  test(`shows a readable error for a ${name}`, async ({ page }) => {
    await page.route(url, (route) => route.fulfill(response));
    await page.goto('/');
    await expect(page.locator('#error-message')).toContainText(message);
    await expect(page.locator('#start')).toBeHidden();
    if (name === 'off-contract tour.json') await page.screenshot({ path: `${shots}/10-error.png` });
  });
}

test('the dev server answers 404 for an absent asset rather than the page', async ({ request }) => {
  expect((await request.get('/models/nope.glb')).status()).toBe(404);
});

/** Serves the fixture tour with two extra markers above the tower, one of them long-range. */
async function addFarMarkers(page: Page) {
  await page.route('**/data/tour.json', async (route) => {
    const tour = await (await route.fetch()).json();
    const [template] = tour.highlights;
    tour.highlights.push(
      { ...template, id: 'far-ranged', title: 'PLACEHOLDER Far finial', position: [-5, -0.8, 15], range: 100 },
      { ...template, id: 'far-default', title: 'PLACEHOLDER Far default', position: [-5, 0.8, 15] },
    );
    await route.fulfill({ json: tour });
  });
}

walkTest('a long-range marker shows and opens beyond 18 m; a default one does not', async ({ page }) => {
  await addFarMarkers(page);
  await page.reload();
  await page.locator('#begin').click();
  const ranged = page.locator('.marker[data-id="far-ranged"]');
  const usual = page.locator('.marker[data-id="far-default"]');

  await setPose(page, 13, 0, 0, 270, 30); // about 22 m from both
  await expect(ranged).toBeVisible();
  await expect(usual).toBeHidden();
  await expect(ranged).toHaveClass('marker distant');
  const dot = await ranged.evaluate((el) => parseFloat(getComputedStyle(el, '::after').width));
  expect(dot).toBeGreaterThanOrEqual(8);
  await page.screenshot({ path: `${shots}/11-far-marker.png` });
  await ranged.click();
  await expect(page.locator('#panel-title')).toHaveText('PLACEHOLDER Far finial');

  // The same default marker does show from within 18 m, so distance was what hid it.
  await setPose(page, 0, 1.2, 0, 270, 70);
  await expect(usual).toBeVisible();
  await expect(ranged).toHaveClass('marker');
});

/** Adds a 3 m wall across the approach at x = 16 to the fixture collision model, by editing its glTF JSON. */
async function addWall(page: Page, role: string | undefined) {
  await page.route('**/models/collision.glb', async (route) => {
    const glb = await (await route.fetch()).body();
    const jsonLength = glb.readUInt32LE(12);
    const gltf = JSON.parse(glb.subarray(20, 20 + jsonLength).toString());
    const source = gltf.nodes.find((n: { name?: string }) => n.name === 'test-wall'); // 0.4 x 3 x 8 m
    const added = gltf.nodes.push({ name: 'added-wall', mesh: source.mesh, translation: [16, 1.5, 0], extras: role ? { role } : {} });
    gltf.scenes[0].nodes.push(added - 1);
    const text = JSON.stringify(gltf);
    const json = Buffer.from(text.padEnd(Math.ceil(Buffer.byteLength(text) / 4) * 4, ' '));
    const rest = glb.subarray(20 + jsonLength);
    const header = Buffer.from(glb.subarray(0, 20));
    header.writeUInt32LE(20 + json.length + rest.length, 8);
    header.writeUInt32LE(json.length, 12);
    await route.fulfill({ body: Buffer.concat([header, json, rest]) });
  });
}

for (const role of ['bounds', undefined]) {
  const name = role ? 'a bounds mesh blocks walking without hiding a marker' : 'an ordinary wall there blocks and hides';
  walkTest(name, async ({ page }) => {
    await addWall(page, role);
    await page.reload();
    await page.locator('#begin').click();
    await page.mouse.move(720, 450);
    const marker = page.locator('.marker[data-id="fake-stair"]');
    // From the spawn the wall stands between the eye and this marker, about 16 m away.
    if (role) await expect(marker).toBeVisible();
    else {
      await page.waitForTimeout(500);
      await expect(marker).toBeHidden();
    }
    await swipe(page, 100, 40);
    const x = (await position(page)).x;
    expect(x).toBeGreaterThan(16.2 + 0.25);
    expect(x).toBeLessThan(17);
  });
}
