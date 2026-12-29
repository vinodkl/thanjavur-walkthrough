import {
  AdditiveBlending, BufferGeometry, CanvasTexture, Color, Float32BufferAttribute, Group, MathUtils, PointLight,
  Points, PointsMaterial, SRGBColorSpace, Vector3,
} from 'three';
import { blenderToThree } from './coords.ts';

/** flame: the hall's standing lamps. bulb: the warm-white electric light of the aisle. core: the dim tower rooms. */
type Kind = 'flame' | 'bulb' | 'core';
interface Lamp { at: Vector3; strength: number; kind: Kind }

const lamp = (x: number, y: number, z: number, strength: number, kind: Kind = 'core'): Lamp =>
  ({ at: new Vector3(...blenderToThree([x, y, z])), strength, kind });

/** Every 5 m round the square passage at x or y = ±8.15. */
const ring = (z: number, strength: number): Lamp[] => {
  const r = 8.15;
  return Array.from({ length: 13 }, (_, i) => {
    const s = (i / 13) * 8 * r;
    const side = Math.floor(s / (2 * r));
    const t = (s % (2 * r)) - r;
    const [x, y] = [[r, t], [-t, r], [-r, -t], [t, -r]][side]!;
    return lamp(x!, y!, z, strength);
  });
};

/** Blender coordinates, as reported by the workers who built the rooms. */
const LAMPS: Lamp[] = [
  // sanctum
  lamp(0.45, 1.75, 8.9, 140), lamp(0.45, -1.75, 8.9, 140), lamp(3.4, 3.3, 7, 70), lamp(3.4, -3.3, 7, 70),
  lamp(-2.6, 0, 9.5, 60), lamp(5.2, 0, 8.6, 55),
  lamp(4.4, 1.5, 8.2, 80), // lights the lingam for a visitor in the doorway; inside the wall, so no glow shows
  // beside the two guardians of the sanctum door
  lamp(8.6, 2, 8, 30), lamp(8.6, -2, 8, 30),
  // lower passage (the murals) and the dance gallery above it
  ...ring(8.6, 26), // gentle, so that the paintings keep their own colours
  ...ring(15.9, 16),
  // halls: hanging lamps down the aisle, warmer toward the sanctum
  ...[26.3, 35.5, 44.7, 58].map((x) => lamp(x, 0, 8.9, 80, 'bulb')),
  lamp(14.9, 0, 8.7, 55), lamp(15.1, 3.1, 8.4, 35),
  // halls: standing lamps
  ...[21.5, 52.1].flatMap((x) => [lamp(x, 1.75, 6.3, 25, 'flame'), lamp(x, -1.75, 6.3, 25, 'flame')]),
  lamp(13, 0.75, 6.3, 25, 'flame'), lamp(13, -0.75, 6.3, 25, 'flame'),
];

const COLOUR = { flame: new Color('#ffc088'), bulb: new Color('#ffdcb4'), core: new Color('#ffe0c2') };
// how far each reaches and how fast it falls off: the tower rooms have pools of light with dusk between
const REACH = { flame: 13, bulb: 13, core: 8.5 };
const DECAY = { flame: 1.5, bulb: 1.5, core: 2 };
const LIVE = 5; // real lights, moved to the nearest lamps; no shadows
const POWER = 0.2; // strength to light intensity

function glowTexture(): CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 64;
  const g = canvas.getContext('2d')!;
  const fade = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  fade.addColorStop(0, 'rgba(255,255,255,1)');
  fade.addColorStop(0.18, 'rgba(255,240,215,0.9)');
  fade.addColorStop(0.45, 'rgba(255,190,110,0.22)');
  fade.addColorStop(1, 'rgba(255,160,80,0)');
  g.fillStyle = fade;
  g.fillRect(0, 0, 64, 64);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  return texture;
}

export function createLamps() {
  const group = new Group();
  const lights = Array.from({ length: LIVE }, () => new PointLight('#ffa04c', 0, 13, 1.5));
  group.add(...lights);

  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new Float32BufferAttribute(LAMPS.flatMap((l) => l.at.toArray()), 3));
  geometry.setAttribute('color', new Float32BufferAttribute(LAMPS.flatMap((l) => COLOUR[l.kind].toArray()), 3));
  const glows = new Points(
    geometry,
    new PointsMaterial({ size: 0.42, map: glowTexture(), vertexColors: true, transparent: true, depthWrite: false, blending: AdditiveBlending, fog: false }),
  );
  group.add(glows);

  const distance = LAMPS.map(() => 0);
  const order = LAMPS.map((_, i) => i);
  let time = 0;

  return {
    group,
    /** near: 0 in the open, 1 under a roof. Lamps in the open are switched off altogether, and cost nothing. */
    update(p: Vector3, near: number, dt: number, still: boolean): void {
      time += dt;
      // another floor counts as further away
      for (let i = 0; i < LAMPS.length; i++) {
        const at = LAMPS[i]!.at;
        distance[i] = Math.hypot(at.x - p.x, at.z - p.z, (at.y - p.y - 1) * 2);
      }
      order.sort((a, b) => distance[a]! - distance[b]!);
      group.visible = near > 0.02 && distance[order[0]!]! < 25;
      if (!group.visible) return;
      const beyond = distance[order[LIVE]!]!;
      lights.forEach((light, n) => {
        const i = order[n]!;
        const { at, strength, kind } = LAMPS[i]!;
        // fades to nothing as it becomes the furthest of the live ones, so that a change of lamp cannot be seen
        const share = MathUtils.clamp((beyond - distance[i]!) / (beyond * 0.3 + 0.01), 0, 1);
        const flicker = kind !== 'bulb' && !still ? 1 + 0.07 * Math.sin(time * 11 + i) + 0.05 * Math.sin(time * 17.3 + i * 2) : 1;
        light.position.copy(at);
        light.distance = REACH[kind];
        light.decay = DECAY[kind];
        light.color.copy(COLOUR[kind]);
        light.intensity = strength * POWER * share * flicker * near;
      });
    },
  };
}
