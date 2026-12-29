import { PerspectiveCamera, Vector3, type Scene, type WebGLRenderer } from 'three';
import type { Tour } from './tourData.ts';
import type { Walker } from './walker.ts';

interface Deps {
  walker: Walker;
  camera: PerspectiveCamera;
  canvas: HTMLCanvasElement;
  renderer: WebGLRenderer;
  scene: Scene;
  world: unknown;
  findPath: unknown;
  environment: { readonly indoor: number; readonly shade: number };
  tour: Tour;
  frames: () => number;
  cutToStop: (index: number) => void;
}

/** window.__walk, for automated testing (dev server only). Coordinates are three.js world metres. */
export function installDevHooks({ walker, camera, canvas, renderer, scene, environment, tour, frames, cutToStop, world, findPath }: Deps) {
  const api = {
    /** For profiling. */
    gl: { renderer, scene, camera, world, findPath },
    get position() {
      const { x, y, z } = walker.body.feet;
      return { x, y, z };
    },
    get yaw() { return walker.yaw; },
    get fov() { return camera.fov; },
    get moving() { return walker.moving; },
    get grounded() { return walker.body.grounded; },
    get recoveries() { return walker.body.recoveries; },
    get indoor() { return environment.indoor; },
    get shade() { return environment.shade; },
    get frames() { return frames(); },
    get drawCalls() { return renderer.info.render.calls; },
    /** Jumps straight to a stop. */
    teleport(stopId: string) {
      const index = tour.stops.findIndex((s) => s.id === stopId);
      if (index < 0) throw new Error(`No stop "${stopId}"`);
      cutToStop(index);
    },
    /** Places the visitor at any point, facing yawDegrees (0 = north, 90 = east). */
    setPose(x: number, y: number, z: number, heading: number, pitchDegrees = 0) {
      walker.jumpTo({ feet: new Vector3(x, y, z), lookAt: new Vector3(x, y + 1.65, z - 1) });
      walker.yaw = (-heading * Math.PI) / 180;
      walker.pitch = (pitchDegrees * Math.PI) / 180;
      walker.sync();
    },
    simulateWheel(deltaX: number, deltaY: number, options: { ctrlKey?: boolean } = {}) {
      canvas.dispatchEvent(new WheelEvent('wheel', { deltaX, deltaY, bubbles: true, cancelable: true, ...options }));
    },
    /** Strolls toward a point, as a ground click would. */
    moveTo(x: number, y: number, z: number) {
      walker.strollTo(new Vector3(x, y, z));
    },
  };
  Object.assign(window, { __walk: api });
  return api;
}

export type WalkHooks = ReturnType<typeof installDevHooks>;
