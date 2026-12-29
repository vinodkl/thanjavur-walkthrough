/**
 * Fast, browser-free rehearsal of the route and wall samples with the viewer's own Body class.
 * node tests/e2e/real/simulate.ts
 */
import { readFileSync } from 'node:fs';
import { Vector3 } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { Body, CollisionWorld } from '../../../src/collision.ts';
import { legs, walls, type Point } from './route.ts';

const bytes = readFileSync(new URL('../../../public/models/collision.glb', import.meta.url));
const gltf = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length), '');
const world = CollisionWorld.fromScene(gltf.scene);
const v = ([x, y, z]: Point) => new Vector3(x, z, -y);

let biggestStep = 0; // largest change of floor height within one frame of walking
function walk(body: Body, to: Point): { reached: boolean; at: string } {
  let stall = 0;
  for (let i = 0; i < 20000; i++) {
    const dx = to[0] - body.feet.x;
    const dz = -to[1] - body.feet.z;
    const left = Math.hypot(dx, dz);
    if (left < 0.12) break;
    const step = Math.min(left, 2.2 / 60);
    const y = body.feet.y;
    body.move((dx / left) * step, (dz / left) * step, 1 / 60);
    biggestStep = Math.max(biggestStep, Math.abs(body.feet.y - y));
    const now = Math.hypot(to[0] - body.feet.x, -to[1] - body.feet.z);
    stall = left - now < step * 0.3 ? stall + 1 : 0;
    if (stall > 30) break;
  }
  const f = body.feet;
  return {
    reached: Math.hypot(to[0] - f.x, -to[1] - f.z) < 0.2 && Math.abs(f.y - to[2]) < 0.2,
    at: `(${f.x.toFixed(2)}, ${(-f.z).toFixed(2)}, ${f.y.toFixed(2)})`,
  };
}

let failures = 0;
for (const leg of legs) {
  const body = new Body(world);
  body.place(v(leg.points[0]!));
  for (const point of leg.points) {
    const r = walk(body, point);
    if (!r.reached) {
      console.log(`FAIL ${leg.name}: wanted (${point.join(', ')}), stopped at ${r.at}`);
      failures++;
      break;
    }
  }
}
console.log(`largest floor step along the route: ${biggestStep.toFixed(3)} m`);
if (biggestStep > 0.15) failures++;
for (const w of walls) {
  const body = new Body(world);
  body.place(v(w.from));
  if (Math.abs(body.feet.y - w.from[2]) > 0.2) {
    console.log(`FAIL wall ${w.name}: start floor is ${body.feet.y.toFixed(2)}, not ${w.from[2]}`);
    failures++;
  }
  walk(body, w.to);
  const at = w.axis === 'x' ? body.feet.x : -body.feet.z;
  const i = w.axis === 'x' ? 0 : 1;
  const sign = Math.sign(w.to[i] - w.from[i]);
  // the body must stop at the surface: not past it, and not far short of it
  const gap = sign === 0 ? Math.sign(w.to[0] - w.from[0]) * (w.limit - at) : sign * (w.limit - at);
  if (gap < 0.2 || gap > 1.0) {
    console.log(`FAIL wall ${w.name}: stopped ${gap.toFixed(2)} m from the face at ${w.limit} (${w.axis}=${at.toFixed(2)})`);
    failures++;
  }
}
// every stop can be walked to from somewhere on the route
const { stops } = JSON.parse(readFileSync(new URL('../../../public/data/tour.json', import.meta.url), 'utf8')) as { stops: { id: string; position: Point }[] };
for (const stop of stops) {
  const spot = stop.position;
  const near = legs.flatMap((leg) => leg.points)
    .filter((p) => Math.abs(p[2] - spot[2]) < 0.7)
    .sort((a, b) => Math.hypot(a[0] - spot[0], a[1] - spot[1]) - Math.hypot(b[0] - spot[0], b[1] - spot[1]));
  const ok = near.slice(0, 8).some((from) => {
    const body = new Body(world);
    body.place(v(from));
    return walk(body, spot).reached;
  });
  if (!ok) {
    console.log(`FAIL stop ${stop.id}: cannot walk to it`);
    failures++;
  }
}
console.log(`${legs.length} legs, ${walls.length} walls, ${failures} failures`);
process.exitCode = failures ? 1 : 0;
