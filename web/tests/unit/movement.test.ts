import { BoxGeometry, Group, Mesh, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { Body, CollisionWorld, planStraightWalk, RADIUS } from '../../src/collision.ts';
import { Glide } from '../../src/motion.ts';

/** Floor, a thin wall at x = 3, a 0.25 m kerb at x = -2, and a 1.2 m block at z = 4. */
function world(): CollisionWorld {
  const group = new Group();
  const box = (w: number, h: number, d: number, x: number, y: number, z: number) => {
    const mesh = new Mesh(new BoxGeometry(w, h, d));
    mesh.position.set(x, y, z);
    group.add(mesh);
  };
  box(20, 0.5, 20, 0, -0.25, 0);
  box(0.05, 3, 8, 3, 1.5, 0);
  box(1, 0.25, 8, -2, 0.125, 0);
  box(2, 1.2, 1, 0, 0.6, 4);
  return CollisionWorld.fromScene(group);
}
const at = (x: number, z: number) => {
  const body = new Body(world());
  body.place(new Vector3(x, 0, z));
  return body;
};

describe('capsule movement', () => {
  it.each([1 / 120, 1 / 10, 1 / 4])('does not tunnel through a thin wall at dt = %f', (dt) => {
    const body = at(0, 0);
    for (let i = 0; i < 40; i++) body.move(6 * dt, 0, dt);
    expect(body.feet.x).toBeLessThan(3 - RADIUS);
    expect(body.feet.x).toBeGreaterThan(1.5);
  });
  it('does not tunnel even with one huge displacement', () => {
    const body = at(0, 0);
    body.move(10, 0, 0.25);
    expect(body.feet.x).toBeLessThan(3);
  });
  it('steps up a kerb and back down', () => {
    const body = at(0, 0);
    for (let i = 0; i < 20; i++) body.move(-0.1, 0, 1 / 60);
    expect(body.feet.y).toBeCloseTo(0.25, 2);
    for (let i = 0; i < 12; i++) body.move(-0.1, 0, 1 / 60);
    expect(body.feet.y).toBeCloseTo(0, 2);
  });
  it('is stopped by a ledge taller than a step', () => {
    const body = at(0, 2);
    for (let i = 0; i < 30; i++) body.move(0, 0.1, 1 / 60);
    expect(body.feet.z).toBeLessThan(3.5);
    expect(body.feet.y).toBeCloseTo(0, 2);
  });
  it('returns to the last safe position after falling out of the world', () => {
    const body = at(0, -5);
    for (let i = 0; i < 60; i++) body.move(0, -0.05, 1 / 60);
    for (let i = 0; i < 400 && body.recoveries === 0; i++) body.move(0, i < 100 ? -0.1 : 0, 1 / 30);
    expect(body.recoveries).toBe(1);
    expect(body.feet.y).toBeCloseTo(0, 2);
    expect(Math.abs(body.feet.z)).toBeLessThan(10);
  });
  it('plans a clear straight walk and refuses a blocked one', () => {
    const w = world();
    expect(planStraightWalk(w, new Vector3(0, 0, 0), new Vector3(2, 0, 0))).not.toBeNull();
    expect(planStraightWalk(w, new Vector3(0, 0, 0), new Vector3(5, 0, 0))).toBeNull();
  });
});

describe('swipe glide', () => {
  const travel = (fps: number) => {
    const glide = new Glide();
    glide.push(1, 0.13, 10);
    let total = 0;
    for (let i = 0; i < fps * 2; i++) total += glide.step(1 / fps, 0.13);
    return { total, velocity: glide.velocity };
  };
  it('covers the same distance at any frame rate and settles', () => {
    for (const fps of [15, 60, 120]) {
      expect(travel(fps).total).toBeCloseTo(1, 2);
      expect(travel(fps).velocity).toBe(0);
    }
  });
  it('caps a hard flick', () => {
    const glide = new Glide();
    for (let i = 0; i < 100; i++) glide.push(5, 0.13, 2.8);
    expect(glide.velocity).toBe(2.8);
  });
});

describe('boundary meshes', () => {
  /** A floor and a 3 m wall at x = 3, optionally marked as a site boundary (on the mesh or its group). */
  function site(mark: 'mesh' | 'group' | 'none'): CollisionWorld {
    const floor = new Mesh(new BoxGeometry(20, 0.5, 20));
    floor.position.y = -0.25;
    const wall = new Mesh(new BoxGeometry(0.2, 3, 20));
    wall.position.set(3, 1.5, 0);
    const holder = new Group();
    holder.add(wall);
    if (mark !== 'none') (mark === 'mesh' ? wall : holder).userData.role = 'bounds';
    return CollisionWorld.fromScene(new Group().add(floor, holder));
  }
  const eye = new Vector3(0, 1.65, 0);
  const east = new Vector3(1, 0, 0);
  const down = new Vector3(6, -1.65, 0).normalize(); // aimed at the ground beyond the wall

  it.each(['mesh', 'group'] as const)('blocks but neither hides nor takes clicks (role on the %s)', (mark) => {
    const world = site(mark);
    const body = new Body(world);
    body.place(new Vector3(0, 0, 0));
    body.move(8, 0, 0.25);
    expect(body.feet.x).toBeLessThan(2.9 - RADIUS + 0.01);
    expect(world.raycast(eye, east)).toBe(Infinity);
    expect(world.groundAt(eye, down, 60)?.x).toBeCloseTo(6, 1);
  });
  it('leaves an ordinary wall opaque to both', () => {
    const world = site('none');
    expect(world.raycast(eye, east)).toBeCloseTo(2.9, 2);
    expect(world.groundAt(eye, down, 60)).toBeNull();
  });
  it('copes with a file that is nothing but boundary', () => {
    const wall = new Mesh(new BoxGeometry(1, 1, 1));
    wall.userData.role = 'bounds';
    const world = CollisionWorld.fromScene(wall);
    expect(world.raycast(new Vector3(-5, 0, 0), east)).toBe(Infinity);
    expect(world.groundAt(eye, down, 60)).toBeNull();
  });
});
