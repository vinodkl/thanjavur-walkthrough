import { MathUtils, PerspectiveCamera, Vector3 } from 'three';
import { Body, CollisionWorld, EYE_HEIGHT, planStraightWalk } from './collision.ts';
import { yawTowards } from './coords.ts';
import { Glide } from './motion.ts';
import type { Settings } from './settings.ts';

const SWIPE_METRES_PER_PX = 0.008;
const SWIPE_RADIANS_PER_PX = 0.0022;
const SWIPE_MAX_SPEED = 2.8;
const TURN_MAX_SPEED = 1.6;
const KEY_SPEED = 2.2;
const STROLL_SPEED = 2.0;
const MAX_PITCH = MathUtils.degToRad(75);
export const FOV = { min: 38, default: 65, max: 80 };

export interface Pose { feet: Vector3; lookAt: Vector3 }
interface Tour { path: Vector3[]; lengths: number[]; time: number; duration: number; yaw: number; pitch: number; done: () => void }

/** Owns where the visitor is and where they look, and turns input into movement. */
export class Walker {
  readonly body: Body;
  yaw = 0;
  pitch = 0;
  readonly keys = new Set<string>();
  private readonly walk = new Glide();
  private readonly turn = new Glide();
  private target: Vector3 | null = null;
  private stall = 0;
  private tour: Tour | null = null;
  private eyeLag = 0;
  private readonly world: CollisionWorld;
  private readonly camera: PerspectiveCamera;
  private readonly settings: Settings;

  constructor(world: CollisionWorld, camera: PerspectiveCamera, settings: Settings) {
    this.world = world;
    this.camera = camera;
    this.settings = settings;
    this.body = new Body(world);
    camera.rotation.order = 'YXZ';
  }

  get target3(): Vector3 | null {
    return this.target;
  }

  get moving(): boolean {
    return this.tour !== null || this.target !== null || this.walk.velocity !== 0 || this.turn.velocity !== 0;
  }

  /** Drops any automatic or gliding movement. */
  halt(): void {
    this.target = null;
    this.tour = null;
    this.walk.stop();
    this.turn.stop();
  }

  private facing(from: Vector3, lookAt: Vector3): { yaw: number; pitch: number } {
    const flat = Math.hypot(lookAt.x - from.x, lookAt.z - from.z);
    return {
      yaw: yawTowards(from, lookAt),
      pitch: MathUtils.clamp(Math.atan2(lookAt.y - (from.y + EYE_HEIGHT), flat), -MAX_PITCH, MAX_PITCH),
    };
  }

  jumpTo(pose: Pose): void {
    this.halt();
    this.body.place(pose.feet);
    Object.assign(this, this.facing(this.body.feet, pose.lookAt));
    this.eyeLag = 0;
    this.sync();
  }

  /** Walks smoothly to a pose if a straight walk gets there; returns false if it cannot. */
  glideTo(pose: Pose, done: () => void): boolean {
    const path = planStraightWalk(this.world, this.body.feet, pose.feet);
    if (!path) return false;
    this.halt();
    const lengths = [0];
    for (let i = 1; i < path.length; i++) lengths.push(lengths[i - 1]! + path[i]!.distanceTo(path[i - 1]!));
    const distance = lengths.at(-1)!;
    const end = this.facing(path.at(-1)!, pose.lookAt);
    this.tour = { path, lengths, time: 0, duration: MathUtils.clamp(distance / (STROLL_SPEED * 1.3), 0.8, 9), ...end, done };
    return true;
  }

  strollTo(target: Vector3): void {
    this.halt();
    this.target = target.clone();
    this.stall = 0;
  }

  drag(dx: number, dy: number): void {
    this.tour = null;
    this.turn.stop();
    const k = 0.0032 * this.settings.look * (this.camera.fov / FOV.default);
    this.yaw += dx * k;
    this.pitch = MathUtils.clamp(this.pitch + dy * k, -MAX_PITCH, MAX_PITCH);
  }

  private get tau(): number {
    return this.settings.reducedMotion ? 0.04 : 0.13;
  }

  /** Pixel deltas as the browser reports them; positive dy is a swipe up under natural scrolling. */
  swipe(dx: number, dy: number): void {
    const sign = this.settings.invert ? -1 : 1;
    // Mostly-vertical swipes should not wander sideways, and vice versa.
    if (Math.abs(dx) < Math.abs(dy) * 0.5) dx = 0;
    else if (Math.abs(dy) < Math.abs(dx) * 0.5) dy = 0;
    if (dy !== 0) {
      this.target = null;
      this.tour = null;
      this.walk.push(sign * dy * SWIPE_METRES_PER_PX * this.settings.speed, this.tau, SWIPE_MAX_SPEED * this.settings.speed);
    }
    if (dx !== 0) {
      this.tour = null;
      this.turn.push(-sign * dx * SWIPE_RADIANS_PER_PX * this.settings.look, this.tau, TURN_MAX_SPEED);
    }
  }

  pinch(deltaY: number): void {
    this.camera.fov = MathUtils.clamp(this.camera.fov * Math.exp(deltaY * 0.006), FOV.min, FOV.max);
    this.camera.updateProjectionMatrix();
  }

  update(dt: number): void {
    const { body, keys } = this;
    const before = body.feet.y;
    if (this.tour) {
      this.follow(dt);
    } else {
      const axis = (positive: string[], negative: string[]) =>
        (positive.some((k) => keys.has(k)) ? 1 : 0) - (negative.some((k) => keys.has(k)) ? 1 : 0);
      const ahead = axis(['KeyW', 'ArrowUp'], ['KeyS', 'ArrowDown']);
      const side = axis(['KeyD'], ['KeyA']);
      const spin = axis(['ArrowLeft'], ['ArrowRight']);
      if (ahead || side || spin) this.target = null;
      this.yaw += this.turn.step(dt, this.tau) + spin * TURN_MAX_SPEED * 0.8 * dt;

      const fast = keys.has('ShiftLeft') || keys.has('ShiftRight') ? 1.8 : 1;
      const keyStep = (KEY_SPEED * this.settings.speed * fast * dt) / Math.max(1, Math.hypot(ahead, side));
      const forward = this.walk.step(dt, this.tau) + ahead * keyStep;
      const right = side * keyStep;
      const sin = Math.sin(this.yaw);
      const cos = Math.cos(this.yaw);
      let dx = -sin * forward + cos * right;
      let dz = -cos * forward - sin * right;

      const target = this.target;
      let remaining = 0;
      if (target) {
        remaining = Math.hypot(target.x - body.feet.x, target.z - body.feet.z);
        // Ease in over the last half metre.
        const step = Math.min(remaining, STROLL_SPEED * this.settings.speed * Math.min(1, remaining / 0.5 + 0.25) * dt);
        dx = remaining > 0 ? ((target.x - body.feet.x) / remaining) * step : 0;
        dz = remaining > 0 ? ((target.z - body.feet.z) / remaining) * step : 0;
      }
      body.move(dx, dz, dt);
      if (target) {
        const left = Math.hypot(target.x - body.feet.x, target.z - body.feet.z);
        // Stop at obstacles: give up when a step barely brings the target closer.
        this.stall = remaining - left < Math.hypot(dx, dz) * 0.35 ? this.stall + dt : 0;
        if (left < 0.1 || this.stall > 0.2) this.target = null;
      }
    }
    // Soften the camera over steps and kerbs; ramps are already smooth.
    const rise = body.feet.y - before;
    if (Math.abs(rise) < 0.4 && body.grounded) this.eyeLag -= rise;
    this.eyeLag *= Math.exp(-dt / 0.08);
    this.sync();
  }

  private follow(dt: number): void {
    const tour = this.tour!;
    tour.time += dt;
    const t = Math.min(1, tour.time / tour.duration);
    const along = MathUtils.smootherstep(t, 0, 1) * tour.lengths.at(-1)!;
    let i = 1;
    while (i < tour.path.length - 1 && tour.lengths[i]! < along) i++;
    const a = tour.path[i - 1]!;
    const b = tour.path[i] ?? a;
    const span = (tour.lengths[i] ?? 0) - tour.lengths[i - 1]!;
    this.body.place(new Vector3().lerpVectors(a, b, span > 0 ? (along - tour.lengths[i - 1]!) / span : 1));

    // Face the way we walk, then settle on the stop's view over the last stretch.
    const ahead = tour.path.at(-1)!;
    const travelling = Math.hypot(ahead.x - this.body.feet.x, ahead.z - this.body.feet.z) > 0.5;
    const arriving = t > 0.65 || !travelling;
    const yaw = arriving ? tour.yaw : yawTowards(this.body.feet, ahead);
    const k = 1 - Math.exp(-dt * 4);
    this.yaw += Math.atan2(Math.sin(yaw - this.yaw), Math.cos(yaw - this.yaw)) * k;
    this.pitch += ((arriving ? tour.pitch : 0) - this.pitch) * k;
    if (t >= 1) {
      this.yaw = tour.yaw;
      this.pitch = tour.pitch;
      this.tour = null;
      tour.done();
    }
  }

  /** Moves the camera to match the feet and view angles. */
  sync(): void {
    this.camera.position.set(this.body.feet.x, this.body.feet.y + EYE_HEIGHT + this.eyeLag, this.body.feet.z);
    this.camera.rotation.set(this.pitch, this.yaw, 0);
    this.camera.updateMatrixWorld();
  }
}
