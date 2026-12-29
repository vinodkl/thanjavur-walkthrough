/**
 * Writes placeholder temple.glb, collision.glb and tour.json that follow docs/PLAN.md.
 * Usage: node scripts/make-fixtures.ts [outDir=public] [--force]
 * Refuses to overwrite files it did not write itself, so real assets are safe.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { BoxGeometry, BufferAttribute, BufferGeometry, ConeGeometry, CylinderGeometry, Group, Mesh, MeshStandardMaterial, Scene } from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';

// GLTFExporter expects the browser's FileReader; Node only has Blob.
(globalThis as Record<string, unknown>).FileReader ??= class {
  result: ArrayBuffer | null = null;
  onloadend: (() => void) | null = null;
  readAsArrayBuffer(blob: Blob): void {
    void blob.arrayBuffer().then((buffer) => {
      this.result = buffer;
      this.onloadend?.();
    });
  }
};

const MARKER = 'thanjavur-placeholder-fixture';

const materials = {
  ground: new MeshStandardMaterial({ color: '#a8906f', roughness: 1 }),
  wall: new MeshStandardMaterial({ color: '#b5825a', roughness: 0.9 }),
  granite: new MeshStandardMaterial({ color: '#9a8f84', roughness: 0.85 }),
  step: new MeshStandardMaterial({ color: '#c2b09a', roughness: 0.9 }),
  dark: new MeshStandardMaterial({ color: '#3a332e', roughness: 0.6 }),
};

/** A box given by its extent in Blender coordinates, returned in glTF (Y-up) space. */
type Extent = [x0: number, x1: number, y0: number, y1: number, z0: number, z1: number];
interface Part { name: string; part: string; extent: Extent; material: keyof typeof materials }

function box({ name, part, extent: [x0, x1, y0, y1, z0, z1], material }: Part): Mesh {
  const mesh = new Mesh(new BoxGeometry(x1 - x0, z1 - z0, y1 - y0), materials[material]);
  mesh.position.set((x0 + x1) / 2, (z0 + z1) / 2, -(y0 + y1) / 2);
  mesh.name = name;
  mesh.userData = { era: 'unknown', part, confidence: 'approximate' };
  return mesh;
}

const solid = (name: string, part: string, extent: Extent, material: keyof typeof materials = 'wall'): Part => ({ name, part, extent, material });

// Shared by the visible model and the collision model. All numbers are invented.
const parts: Part[] = [
  solid('ground', 'courtyard', [-30, 30, -22, 22, -0.5, 0], 'ground'),
  solid('perimeter-west', 'perimeter', [-24.5, -24, -16.5, 16.5, 0, 3]),
  solid('perimeter-north', 'perimeter', [-24, 24, 16, 16.5, 0, 3]),
  solid('perimeter-south', 'perimeter', [-24, 24, -16.5, -16, 0, 3]),
  solid('perimeter-east-n', 'perimeter', [24, 24.5, 1.5, 16.5, 0, 3]),
  solid('perimeter-east-s', 'perimeter', [24, 24.5, -16.5, -1.5, 0, 3]),
  solid('test-wall', 'test-wall', [8, 8.4, 4, 12, 0, 3]),
  solid('platform', 'platform', [-9, 2, -6, 6, 0, 1.2], 'granite'),
  solid('room-west', 'dark-room', [-8, -7.6, -4, 4, 1.2, 4.7], 'granite'),
  solid('room-north', 'dark-room', [-7.6, -2.4, 3.6, 4, 1.2, 4.7], 'granite'),
  solid('room-south', 'dark-room', [-7.6, -2.4, -4, -3.6, 1.2, 4.7], 'granite'),
  solid('room-east-n', 'dark-room', [-2.4, -2, 0.6, 4, 1.2, 4.7]),
  solid('room-east-s', 'dark-room', [-2.4, -2, -4, -0.6, 1.2, 4.7]),
  solid('lintel', 'dark-room', [-2.4, -2, -0.6, 0.6, 3.6, 4.7]),
  solid('roof', 'dark-room', [-8, -2, -4, 4, 4.7, 5.1], 'granite'),
  solid('plinth', 'dark-room', [-7.2, -6.2, -0.5, 0.5, 1.2, 2.1], 'dark'),
];

function visibleScene(): Scene {
  const group = new Group();
  group.name = 'temple-placeholder';
  group.add(...parts.map(box));
  // Six visible steps, 0.2 m rise and 0.5 m going, from x = 5 up to the platform at x = 2.
  for (let i = 0; i < 6; i++) {
    group.add(box(solid(`step-${i + 1}`, 'stair', [2, 5 - i * 0.5, -1.5, 1.5, i * 0.2, (i + 1) * 0.2], 'step')));
  }
  const extra = (mesh: Mesh, name: string, part: string, x: number, y: number, z: number) => {
    mesh.name = name;
    mesh.userData = { era: 'unknown', part, confidence: 'approximate' };
    mesh.position.set(x, z, -y);
    group.add(mesh);
  };
  for (let i = 0; i < 5; i++) {
    const size = 5 - i * 0.8;
    extra(new Mesh(new BoxGeometry(size, 1.3, size), materials.wall), `tower-tier-${i + 1}`, 'tower', -5, 0, 5.75 + i * 1.3);
  }
  extra(new Mesh(new ConeGeometry(1.1, 2, 8), materials.granite), 'tower-cap', 'tower', -5, 0, 12.6);
  extra(new Mesh(new CylinderGeometry(0.22, 0.28, 0.8, 24), materials.dark), 'placeholder-object', 'dark-room', -6.7, 0, 2.5);
  for (const y of [-9, 9]) {
    for (let x = -18; x <= 18; x += 6) {
      extra(new Mesh(new CylinderGeometry(0.25, 0.3, 2.4, 12), materials.granite), `pillar-${x}-${y}`, 'pillar-row', x, y * 1.5, 1.2);
    }
  }
  const scene = new Scene();
  scene.userData = { fixture: MARKER };
  scene.add(group);
  return scene;
}

/** A solid wedge standing in for the stair. */
function ramp(): Mesh {
  // glTF space: foot at x = 5, y = 0; head at x = 2, y = 1.2; 3 m wide.
  const [a, b, c, d, e, f] = [[5, 0, -1.5], [2, 1.2, -1.5], [2, 0, -1.5], [5, 0, 1.5], [2, 1.2, 1.5], [2, 0, 1.5]] as const;
  const triangles = [a, d, e, a, e, b, a, b, c, d, f, e, a, c, f, a, f, d, c, b, e, c, e, f];
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(triangles.flat()), 3));
  geometry.computeVertexNormals();
  const mesh = new Mesh(geometry, materials.step);
  mesh.name = 'stair-ramp';
  return mesh;
}

function collisionScene(): Scene {
  const scene = new Scene();
  scene.userData = { fixture: MARKER };
  scene.add(...parts.map(box), ramp());
  for (const y of [-13.5, 13.5]) {
    for (let x = -18; x <= 18; x += 6) scene.add(box(solid(`pillar-${x}-${y}`, 'pillar-row', [x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0, 2.4])));
  }
  return scene;
}

const sources = [
  { title: 'FAKE source (example.com)', url: 'https://example.com/placeholder' },
  { title: 'FAKE second source (example.org)', url: 'https://example.org/placeholder' },
];
const highlight = (id: string, title: string, position: number[], stopId: string, status: string, confidence: string) => ({
  id, title, position, stopId, status, confidence, sources,
  summary: 'PLACEHOLDER summary. Nothing here is a fact about the temple.',
  body: 'PLACEHOLDER body text. Banana lighthouse, seventeen purple teacups.\n\nThis second paragraph is also invented filler for testing the panel.',
});
const rect = (id: string, label: string, x0: number, x1: number, y0: number, y1: number) => ({
  id, label, polygon: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
});

const tour = {
  _fixture: MARKER,
  spawn: { position: [20, 0, 0], lookAt: [0, 0, 3.2] },
  stops: [
    { id: 'gate', title: 'PLACEHOLDER Gate', position: [13, 0, 0], lookAt: [-2, 0, 3.2], order: 1 },
    { id: 'porch', title: 'PLACEHOLDER Porch', position: [0, 0, 1.2], lookAt: [-6, 0, 2.6], order: 2 },
    { id: 'chamber', title: 'PLACEHOLDER Dark room', position: [-3.6, 0, 1.2], lookAt: [-6.7, 0, 2.4], order: 3 },
  ],
  highlights: [
    highlight('fake-stair', 'PLACEHOLDER Wobbly stair', [4.4, 1.7, 1.2], 'gate', 'documented', 'measured'),
    highlight('fake-lintel', 'PLACEHOLDER Singing lintel', [-1.85, 0, 3.75], 'porch', 'debated', 'derived'),
    highlight('fake-object', 'PLACEHOLDER Moon cheese', [-6.4, 0, 3.15], 'chamber', 'legend', 'approximate'),
  ],
  map: {
    bounds: { minX: -28, maxX: 28, minY: -20, maxY: 20 },
    footprints: [
      rect('perimeter-n', 'Wall', -24, 24, 16, 16.5), rect('perimeter-s', 'Wall', -24, 24, -16.5, -16),
      rect('perimeter-w', 'Wall', -24.5, -24, -16.5, 16.5), rect('perimeter-e1', 'Wall', 24, 24.5, 1.5, 16.5),
      rect('perimeter-e2', 'Wall', 24, 24.5, -16.5, -1.5), rect('test-wall', 'Test wall', 8, 8.4, 4, 12),
      rect('platform', 'Platform', -9, 2, -6, 6), rect('dark-room', 'Dark room', -8, -2, -4, 4),
      rect('stair', 'Stair', 2, 5, -1.5, 1.5),
    ],
  },
};

const args = process.argv.slice(2);
const force = args.includes('--force');
const outDir = args.find((a) => !a.startsWith('--')) ?? 'public';
const files = ['models/temple.glb', 'models/collision.glb', 'data/tour.json'].map((f) => join(outDir, f));
const foreign = files.filter((f) => existsSync(f) && !readFileSync(f).includes(MARKER));
if (foreign.length > 0 && !force) {
  console.error(`Not overwriting files that are not fixtures: ${foreign.join(', ')}\nPass --force to replace them.`);
  process.exit(1);
}

const exporter = new GLTFExporter();
const glb = async (scene: Scene) => Buffer.from((await exporter.parseAsync(scene, { binary: true })) as ArrayBuffer);
const outputs = [await glb(visibleScene()), await glb(collisionScene()), JSON.stringify(tour, null, 2) + '\n'];
files.forEach((file, i) => {
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, outputs[i]!);
  console.log(`wrote ${file}`);
});
