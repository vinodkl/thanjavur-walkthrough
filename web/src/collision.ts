import { Box3, BufferAttribute, BufferGeometry, DoubleSide, InstancedMesh, Line3, Matrix4, Mesh, Object3D, Ray, Vector3 } from 'three';
import { MeshBVH } from 'three-mesh-bvh';

export const EYE_HEIGHT = 1.65;
export const BODY_HEIGHT = 1.72;
export const RADIUS = 0.28;
export const STEP_HEIGHT = 0.35;
const WALKABLE_Y = Math.cos((50 * Math.PI) / 180);
const MAX_SUBSTEP = 0.08; // well under RADIUS, so a wall can never be skipped over
const GRAVITY = 9.81;
const FALL_LIMIT = 8; // metres below the lowest collision triangle before recovery
const PROBES: [number, number][] = [[0, 0], [0.15, 0], [-0.15, 0], [0, 0.15], [0, -0.15]];

/** True for invisible site-boundary meshes. A multi-material node carries the role on its parent group. */
function isBoundary(node: Object3D | null): boolean {
  for (; node; node = node.parent) if (node.userData.role === 'bounds') return true;
  return false;
}

function bvhFrom(positions: number[]): MeshBVH {
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(positions), 3));
  return new MeshBVH(geometry);
}

export class CollisionWorld {
  /** Everything that blocks the visitor. */
  readonly bvh: MeshBVH;
  /** The same without boundary meshes: what can hide a marker, roof the visitor or be clicked. */
  private readonly solid: MeshBVH | null;
  readonly bounds = new Box3();

  constructor(geometry: BufferGeometry, solid?: MeshBVH | null) {
    this.bvh = new MeshBVH(geometry);
    this.solid = solid === undefined ? this.bvh : solid;
    geometry.computeBoundingBox();
    this.bounds.copy(geometry.boundingBox!);
  }

  /** Bakes every mesh under root (including instances and quantised attributes) into one BVH. */
  static fromScene(root: Object3D): CollisionWorld {
    const positions: number[] = [];
    const solid: number[] = [];
    let boundaries = false;
    const v = new Vector3();
    const matrix = new Matrix4();
    root.updateMatrixWorld(true);
    root.traverse((node) => {
      if (!(node instanceof Mesh)) return;
      const geometry = node.geometry as BufferGeometry;
      const position = geometry.getAttribute('position');
      const index = geometry.getIndex();
      const count = index ? index.count : position.count;
      const instances = node instanceof InstancedMesh ? node.count : 1;
      const boundary = isBoundary(node);
      boundaries ||= boundary;
      for (let n = 0; n < instances; n++) {
        matrix.copy(node.matrixWorld);
        if (node instanceof InstancedMesh) {
          const local = new Matrix4();
          node.getMatrixAt(n, local);
          matrix.multiply(local);
        }
        for (let i = 0; i < count; i++) {
          v.fromBufferAttribute(position, index ? index.getX(i) : i).applyMatrix4(matrix);
          positions.push(v.x, v.y, v.z);
          if (!boundary) solid.push(v.x, v.y, v.z);
        }
      }
    });
    if (positions.length === 0) throw new Error('collision.glb contains no mesh triangles');
    const merged = new BufferGeometry();
    merged.setAttribute('position', new BufferAttribute(new Float32Array(positions), 3));
    // Without boundary meshes one BVH serves both purposes.
    if (!boundaries) return new CollisionWorld(merged);
    return new CollisionWorld(merged, solid.length > 0 ? bvhFrom(solid) : null);
  }

  /** Distance to the first real surface along a ray, or Infinity. Boundary meshes are see-through. */
  raycast(origin: Vector3, direction: Vector3, far = Infinity): number {
    const hit = this.solid?.raycastFirst(new Ray(origin, direction), DoubleSide, 0, far);
    return hit ? hit.distance : Infinity;
  }

  /** Where a click along this ray would stroll to: the first real surface, if it is ground. */
  groundAt(origin: Vector3, direction: Vector3, far: number): Vector3 | null {
    const distance = this.raycast(origin, direction, far);
    if (distance === Infinity) return null;
    const point = origin.clone().addScaledVector(direction, distance);
    const surface = this.surfaceBelow(point.x, point.y + 0.05, point.z, this.solid);
    // A wall hit has no walkable surface at the height that was clicked.
    return surface?.walkable && Math.abs(surface.y - point.y) < 0.06 ? point : null;
  }

  /** The surface under a point: its height and whether it is flat enough to stand on. */
  surfaceBelow(x: number, fromY: number, z: number, bvh: MeshBVH | null = this.bvh): { y: number; walkable: boolean } | null {
    const hit = bvh?.raycastFirst(new Ray(new Vector3(x, fromY, z), new Vector3(0, -1, 0)), DoubleSide);
    if (!hit?.face) return null;
    return { y: hit.point.y, walkable: Math.abs(hit.face.normal.y) >= WALKABLE_Y };
  }
}

/** The visitor: a capsule that walls push sideways, floating one step height above the ground. */
export class Body {
  readonly feet = new Vector3();
  readonly lastSafe = new Vector3();
  grounded = true;
  recoveries = 0;
  private vy = 0;
  private safeTimer = 0;
  private readonly world: CollisionWorld;
  private readonly segment = new Line3();
  private readonly box = new Box3();
  private readonly triPoint = new Vector3();
  private readonly capPoint = new Vector3();
  private readonly normal = new Vector3();

  constructor(world: CollisionWorld) {
    this.world = world;
  }

  /** Places the feet at a point, settling onto ground within a step above or a metre below. */
  place(position: Vector3): void {
    this.feet.copy(position);
    const ground = this.ground();
    if (ground !== null && position.y - ground < 1) this.feet.y = ground;
    this.vy = 0;
    this.grounded = ground !== null && this.feet.y === ground;
    this.lastSafe.copy(this.feet);
  }

  /** Advances by a horizontal displacement over dt seconds, with walls, steps and gravity. */
  move(dx: number, dz: number, dt: number): void {
    const steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / MAX_SUBSTEP), Math.ceil(dt / (1 / 60)));
    for (let i = 0; i < steps; i++) {
      this.feet.x += dx / steps;
      this.feet.z += dz / steps;
      this.pushOutOfWalls();
      this.settle(dt / steps);
    }
    if (this.feet.y < this.world.bounds.min.y - FALL_LIMIT) {
      this.feet.copy(this.lastSafe);
      this.vy = 0;
      this.grounded = true;
      this.recoveries++;
    }
  }

  private ground(): number | null {
    let best: number | null = null;
    for (const [ox, oz] of PROBES) {
      const s = this.world.surfaceBelow(this.feet.x + ox, this.feet.y + STEP_HEIGHT, this.feet.z + oz);
      if (s?.walkable && (best === null || s.y > best)) best = s.y;
    }
    return best;
  }

  private settle(dt: number): void {
    const ground = this.ground();
    if (this.grounded && ground !== null && ground >= this.feet.y - STEP_HEIGHT) {
      this.feet.y = ground;
      this.vy = 0;
    } else {
      this.vy = Math.max(this.vy - GRAVITY * dt, -40);
      const next = this.feet.y + this.vy * dt;
      if (ground !== null && next <= ground) {
        this.feet.y = ground;
        this.vy = 0;
        this.grounded = true;
      } else {
        this.feet.y = next;
        this.grounded = false;
      }
    }
    this.safeTimer += dt;
    if (this.grounded && this.safeTimer > 0.5 && this.wellSupported()) {
      this.lastSafe.copy(this.feet);
      this.safeTimer = 0;
    }
  }

  /** True when ground exists all around, so recovery never returns the visitor to a brink. */
  private wellSupported(): boolean {
    return PROBES.every(([ox, oz]) => {
      const s = this.world.surfaceBelow(this.feet.x + ox * 4, this.feet.y + STEP_HEIGHT, this.feet.z + oz * 4);
      return s !== null && s.walkable && Math.abs(s.y - this.feet.y) < STEP_HEIGHT;
    });
  }

  private pushOutOfWalls(): void {
    const { segment, box, triPoint, capPoint, normal } = this;
    for (let iteration = 0; iteration < 3; iteration++) {
      segment.start.set(this.feet.x, this.feet.y + STEP_HEIGHT + RADIUS, this.feet.z);
      segment.end.set(this.feet.x, this.feet.y + BODY_HEIGHT - RADIUS, this.feet.z);
      box.makeEmpty().expandByPoint(segment.start).expandByPoint(segment.end).expandByScalar(RADIUS);
      let pushed = false;
      this.world.bvh.shapecast({
        intersectsBounds: (bounds) => bounds.intersectsBox(box),
        intersectsTriangle: (triangle) => {
          const distance = triangle.closestPointToSegment(segment, triPoint, capPoint);
          if (distance >= RADIUS) return false;
          let x = capPoint.x - triPoint.x;
          let z = capPoint.z - triPoint.z;
          const y = capPoint.y - triPoint.y;
          let flat = Math.hypot(x, z);
          if (flat < 1e-6) {
            // Axis is touching the triangle: fall back to its face direction (ignores floors and ceilings).
            triangle.getNormal(normal);
            x = normal.x;
            z = normal.z;
            flat = Math.hypot(x, z);
            if (flat < 0.3) return false;
            x /= flat;
            z /= flat;
            flat = 0;
          } else {
            x /= flat;
            z /= flat;
          }
          const depth = Math.sqrt(Math.max(RADIUS * RADIUS - y * y, 0)) - flat;
          if (depth <= 1e-6) return false;
          segment.start.x += x * depth;
          segment.start.z += z * depth;
          segment.end.x += x * depth;
          segment.end.z += z * depth;
          pushed = true;
          return false;
        },
      });
      if (!pushed) break;
      this.feet.x = segment.start.x;
      this.feet.z = segment.start.z;
    }
  }
}

/**
 * Rehearses a straight walk. Returns the feet positions along it, or null if something is in the
 * way, the walk would involve a fall, or it would end on a different level.
 */
export function planStraightWalk(world: CollisionWorld, from: Vector3, to: Vector3): Vector3[] | null {
  const body = new Body(world);
  body.place(from);
  const path = [body.feet.clone()];
  const remaining = () => Math.hypot(to.x - body.feet.x, to.z - body.feet.z);
  const limit = Math.ceil(remaining() / 0.1) * 2 + 10;
  let previous = remaining();
  for (let i = 0; i < limit && previous > 0.12; i++) {
    const step = Math.min(0.1, previous);
    body.move(((to.x - body.feet.x) / previous) * step, ((to.z - body.feet.z) / previous) * step, 1 / 60);
    const now = remaining();
    if (!body.grounded || previous - now < step * 0.5) return null;
    previous = now;
    path.push(body.feet.clone());
  }
  return previous <= 0.12 && Math.abs(body.feet.y - to.y) < 0.5 ? path : null;
}
