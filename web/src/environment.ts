import {
  ACESFilmicToneMapping, Box3, Color, DirectionalLight, DoubleSide, FogExp2, HemisphereLight, MathUtils, Mesh, Object3D,
  PCFShadowMap, PerspectiveCamera, PointLight, Scene, SRGBColorSpace, Vector3, WebGLRenderer,
} from 'three';
import { Sky } from 'three/examples/jsm/objects/Sky.js';
import type { CollisionWorld } from './collision.ts';
import { createLamps } from './lamps.ts';
import { QUALITY } from './quality.ts';

const MAX_PIXEL_RATIO = QUALITY === 'light' ? 1.5 : 1.75;
const SHADOW_MAP_SIZE = QUALITY === 'light' ? 2048 : 4096;
const SHADOW_HALF = 45; // metres either side of the visitor covered by the shadow map
const SHADOW_STEP = 8; // the shadow map is redrawn only when the visitor crosses one of these cells
// Early morning: low in the east (+X), slightly south (+Z), about 16 degrees up.
const SUN = new Vector3(0.9, 0.29, 0.32).normalize();
// Three situations, blended: open air, shade under an open-sided roof, and an enclosed interior.
// fill and rim are shadowless lights that follow the view, so that forms in shade keep their edges.
const OUTDOOR = { exposure: 0.72, sky: 3.05, fill: 1.0, rim: 0, lamp: 0 };
const SHADE = { exposure: 1.08, sky: 2.3, fill: 1.4, rim: 0.4, lamp: 0 };
const INDOOR = { exposure: 1.3, sky: 0.55, fill: 0.55, rim: 0.45, lamp: 1.4 }; // the rooms' own lamps do the rest
// The sanctum, passages and gallery inside the tower: little fill, so that the lamps make pools of light.
const CORE = { exposure: 1.3, sky: 0.24, fill: 0.2, rim: 0.2, lamp: 0.3 };
type Mood = typeof OUTDOOR;

export function createRenderer(canvas: HTMLCanvasElement): WebGLRenderer {
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, MAX_PIXEL_RATIO));
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.autoUpdate = false; // the temple does not move
  return renderer;
}

export function createEnvironment(scene: Scene, temple: Object3D, renderer: WebGLRenderer) {
  const sky = new Sky();
  sky.scale.setScalar(4000);
  const u = sky.material.uniforms;
  u.sunPosition!.value.copy(SUN);
  u.rayleigh!.value = 1.8;
  u.mieCoefficient!.value = 0.006;
  u.mieDirectionalG!.value = 0.8;
  u.cloudCoverage!.value = 0;
  u.showSunDisc!.value = 1;
  scene.add(sky);
  scene.fog = new FogExp2(new Color('#c9bdae'), 0.0016); // light enough to see the tower across the 360 m site

  const sun = new DirectionalLight('#ffe8d2', 3.2);
  sun.castShadow = true;
  sun.shadow.mapSize.set(SHADOW_MAP_SIZE, SHADOW_MAP_SIZE);
  sun.shadow.radius = 2;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.05;
  const height = new Box3().setFromObject(temple).max.y;
  const reach = Math.max(120, height * 4);
  Object.assign(sun.shadow.camera, { left: -SHADOW_HALF, right: SHADOW_HALF, top: SHADOW_HALF, bottom: -SHADOW_HALF, near: 1, far: reach * 2 });
  sun.shadow.camera.updateProjectionMatrix();
  scene.add(sun, sun.target);

  const hemisphere = new HemisphereLight('#d2dbe8', '#96918a', OUTDOOR.sky);
  const lamp = new PointLight('#ffcb9c', 0, 18, 1.4);
  const fill = new DirectionalLight('#eeeae6', OUTDOOR.fill); // from over the left shoulder
  const rim = new DirectionalLight('#b4c6e6', 0); // grazing from the right
  scene.add(hemisphere, lamp, fill, fill.target, rim, rim.target);
  const offset = new Vector3();
  const lamps = createLamps();
  scene.add(lamps.group);

  temple.traverse((node) => {
    if (!(node instanceof Mesh)) return;
    node.castShadow = node.receiveShadow = true;
    // Casting from both sides closes the slivers of sun that otherwise leak through wall joints.
    for (const material of [node.material].flat()) material.shadowSide = DoubleSide;
  });

  const shadowCell = new Vector3(Infinity, 0, 0);
  const lastPosition = new Vector3(Infinity, 0, 0);
  let indoor = 0; // enclosed and roofed
  let shade = 0; // roofed but open to the sides
  let indoorTarget = 0;
  let shadeTarget = 0;
  let sinceProbe = Infinity;
  const up = [[0, 1, 0], [0.5, 1, 0], [-0.5, 1, 0], [0, 1, 0.5], [0, 1, -0.5]].map((v) => new Vector3().fromArray(v).normalize());
  const around = Array.from({ length: 12 }, (_, i) => {
    const angle = (i / 12) * Math.PI * 2 + 0.1;
    return new Vector3(Math.cos(angle), 0, Math.sin(angle));
  });

  const probe = (world: CollisionWorld, p: Vector3) => {
    const blocked = (rays: Vector3[], far: number) => rays.filter((d) => world.raycast(p, d, far) !== Infinity).length / rays.length;
    const roof = blocked(up, 40);
    // Walls on most sides make an interior; a pavilion's few pillars do not.
    const enclosed = roof > 0 ? MathUtils.smoothstep(blocked(around, 20), 0.5, 0.85) : 0;
    indoorTarget = roof * enclosed;
    shadeTarget = Math.min(1, roof * 2.5) * (1 - enclosed);
  };

  return {
    /** Compiles the shaders with and without the room lamps, so that walking indoors does not stall. */
    async prepare(camera: PerspectiveCamera): Promise<void> {
      await renderer.compileAsync(scene, camera);
      lamps.group.visible = false;
      await renderer.compileAsync(scene, camera);
    },
    get indoor() {
      return indoor;
    },
    get shade() {
      return shade;
    },
    update(camera: PerspectiveCamera, world: CollisionWorld, dt: number, still = false): void {
      const p = camera.position;
      const cell = new Vector3(Math.round(p.x / SHADOW_STEP) * SHADOW_STEP, 0, Math.round(p.z / SHADOW_STEP) * SHADOW_STEP);
      if (!cell.equals(shadowCell)) {
        shadowCell.copy(cell);
        sun.target.position.copy(cell);
        sun.position.copy(cell).addScaledVector(SUN, reach);
        renderer.shadowMap.needsUpdate = true;
      }
      // Eye adaptation. It is gradual while walking, and already done on arriving from a jump.
      const jumped = p.distanceTo(lastPosition) > 3;
      lastPosition.copy(p);
      sinceProbe += dt;
      if (jumped || sinceProbe > 0.15) {
        sinceProbe = 0;
        probe(world, p);
      }
      indoor = jumped ? indoorTarget : MathUtils.damp(indoor, indoorTarget, 1.8, dt);
      shade = jumped ? shadeTarget : MathUtils.damp(shade, shadeTarget, 1.8, dt);
      const core = MathUtils.clamp((13 - Math.max(Math.abs(p.x), Math.abs(p.z))) / 2, 0, 1);
      const inside = (key: keyof Mood) => INDOOR[key] + (CORE[key] - INDOOR[key]) * core;
      const mix = (key: keyof Mood) => OUTDOOR[key] + (SHADE[key] - OUTDOOR[key]) * shade + (inside(key) - OUTDOOR[key]) * indoor;
      renderer.toneMappingExposure = mix('exposure');
      hemisphere.intensity = mix('sky');
      fill.intensity = mix('fill');
      rim.intensity = mix('rim');
      lamp.intensity = mix('lamp');
      lamps.update(p, Math.min(1, indoor + shade), dt, still);

      // Fill, rim and lamp keep their places relative to the viewer.
      fill.position.copy(p).add(offset.set(-0.7, 0.6, 0.45).applyQuaternion(camera.quaternion));
      fill.target.position.copy(p);
      rim.position.copy(p).add(offset.set(1, 0.15, -0.1).applyQuaternion(camera.quaternion));
      rim.target.position.copy(p);
      lamp.position.copy(p).add(offset.set(0.45, 0.35, 0).applyQuaternion(camera.quaternion));
    },
  };
}
