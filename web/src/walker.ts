import { MathUtils, PerspectiveCamera, Vector3 } from 'three';
import { Body, CollisionWorld, EYE_HEIGHT } from './collision.ts';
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
const GUIDE_SPEED = 1.35; // metres a second at speed 1
const LOOK_AHEAD = 3.5; // metres along the way that the eyes rest on
interface Tour { path: Vector3[]; next: number; pace: number; stall: number; looked: number; arrived: boolean; yaw: number; pitch: number; done: () => void; stuck: () => void }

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
  private readonly camera: PerspectiveCamera;
  private readonly settings: Settings;

  constructor(world: CollisionWorld, camera: PerspectiveCamera, settings: Settings) {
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

  /**
   * Walks along the points at a gentle pace, watching the way ahead, then turns to the pose's view.
   * The body is moved as if by hand, so it cannot pass through anything; `stuck` is called if it cannot get on.
   */
  followPath(path: Vector3[], pose: Pose, done: () => void, stuck: () => void): void {
    this.halt();
    const end = this.facing(path.at(-1)!, pose.lookAt);
    this.tour = { path, next: 0, pace: 0, stall: 0, looked: 0, arrived: false, ...end, done, stuck };
  }

  get following(): boolean {
    return this.tour !== null;
  }

  /** Stops following, leaving the visitor where they are. */
  stopFollowing(): void {
    this.tour = null;
  }

  strollTo(target: Vector3): void {
    this.halt();
    this.target = target.clone();
    this.stall = 0;
  }

  drag(dx: number, dy: number): void {
    // Looking round does not stop a guided walk; the eyes go back to the way ahead a little later.
    if (this.tour) this.tour.looked = 2.5;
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
        // Ease in over the last stretch, longer when walking faster.
        const ease = 0.25 * Math.max(1, this.settings.speed);
        const step = Math.min(remaining, STROLL_SPEED * this.settings.speed * Math.min(1, remaining / ease + 0.25) * dt);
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
    // Bounded, so a fast climb up a ramp does not leave the eye far behind.
    this.eyeLag = MathUtils.clamp(this.eyeLag * Math.exp(-dt / 0.08), -0.35, 0.35);
    this.sync();
  }

  private follow(dt: number): void {
    const tour = this.tour!;
    const { feet } = this.body;
    const flat = (p: Vector3) => Math.hypot(p.x - feet.x, p.z - feet.z);
    while (tour.next < tour.path.length - 1 && flat(tour.path[tour.next]!) < 0.25) tour.next++;
    const goal = tour.path[tour.next]!;
    const last = tour.next === tour.path.length - 1;
    const distance = flat(goal);
    if (!tour.arrived) {
      let left = distance;
      for (let i = tour.next + 1; i < tour.path.length; i++) left += tour.path[i]!.distanceTo(tour.path[i - 1]!);
      // Sets off gently and slows down before arriving. Long open stretches are walked a little faster.
      const top = GUIDE_SPEED * this.settings.speed * (left > 25 ? 1.5 : 1);
      tour.pace = MathUtils.damp(tour.pace, Math.min(top, 0.4 + left * 0.9), 2.5, dt);
      const step = Math.min(distance, tour.pace * dt);
      if (distance > 1e-6) this.body.move(((goal.x - feet.x) / distance) * step, ((goal.z - feet.z) / distance) * step, dt);
      tour.stall = distance - flat(goal) < step * 0.3 ? tour.stall + dt : 0;
      if (tour.stall > 0.4 && last && distance < 0.6) tour.arrived = true; // something stands on the very spot
      else if (tour.stall > 1.2) {
        this.tour = null;
        tour.stuck();
        return;
      }
      tour.arrived = last && flat(goal) < 0.12;
    }

    let yaw = tour.yaw;
    let pitch = tour.pitch;
    if (!tour.arrived) {
      let room = LOOK_AHEAD;
      const ahead = feet.clone();
      for (let i = tour.next; i < tour.path.length && room > 0; i++) {
        const span = ahead.distanceTo(tour.path[i]!);
        ahead.lerp(tour.path[i]!, span > room ? room / span : 1);
        room -= span;
      }
      const reach = flat(ahead);
      if (reach > 0.2) {
        yaw = yawTowards(feet, ahead);
        pitch = MathUtils.clamp(Math.atan2(ahead.y - feet.y, reach), -0.4, 0.4);
      } else {
        yaw = this.yaw;
        pitch = this.pitch;
      }
    }
    tour.looked -= dt;
    let off = 0;
    if (tour.looked <= 0) {
      const k = 1 - Math.exp(-dt * 2.2);
      off = Math.atan2(Math.sin(yaw - this.yaw), Math.cos(yaw - this.yaw));
      this.yaw += MathUtils.clamp(off * k, -TURN_MAX_SPEED * dt, TURN_MAX_SPEED * dt);
      this.pitch += (pitch - this.pitch) * k;
    }
    if (tour.arrived && (tour.looked > 0 || Math.abs(off) < 0.02)) {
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
