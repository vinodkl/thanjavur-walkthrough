import { Vector3 } from 'three';
import { planStraightWalk, type CollisionWorld } from './collision.ts';
import { blenderToThree } from './coords.ts';
import { ROUTES } from './routes.ts';

/** The known ways as a graph, searched for the shortest walk between two places. */
export function createPathfinder(world: CollisionWorld) {
  const nodes: Vector3[] = [];
  const links: Set<number>[] = [];
  const ids = new Map<string, number>();
  const node = (p: [number, number, number]) => {
    const key = p.map((n) => n.toFixed(1)).join();
    let id = ids.get(key);
    if (id === undefined) {
      id = nodes.push(new Vector3(...blenderToThree(p))) - 1;
      links.push(new Set());
      ids.set(key, id);
    }
    return id;
  };
  const join = (a: number, b: number) => {
    if (a === b) return;
    links[a]!.add(b);
    links[b]!.add(a);
  };
  for (const route of ROUTES) {
    route.map(node).forEach((id, i, all) => {
      if (i > 0) join(all[i - 1]!, id);
    });
  }

  /** Way points a straight walk really reaches from p, nearest first. */
  const near = (p: Vector3, want = 4): number[] => {
    const order = nodes
      .map((n, id) => ({ id, d: Math.hypot(n.x - p.x, n.z - p.z) + 3 * Math.abs(n.y - p.y) }))
      .filter((c) => c.d < 90)
      .sort((a, b) => a.d - b.d);
    const found: number[] = [];
    for (const { id } of order.slice(0, 16)) {
      if (planStraightWalk(world, p, nodes[id]!)) found.push(id);
      if (found.length === want) break;
    }
    return found;
  };

  /** The points to walk through after `from`, ending at `to`; null if no known way leads there. */
  return (from: Vector3, to: Vector3): Vector3[] | null => {
    if (from.distanceTo(to) < 30 && planStraightWalk(world, from, to)) return [to.clone()];
    const starts = near(from);
    const ends = new Set(near(to));
    if (!starts.length || !ends.size) return null;
    const cost = nodes.map(() => Infinity);
    const back = nodes.map(() => -1);
    const open = new Set(starts);
    for (const s of starts) cost[s] = from.distanceTo(nodes[s]!);
    let best = -1;
    let bestCost = Infinity;
    while (open.size) {
      let at = -1;
      for (const id of open) if (at < 0 || cost[id]! < cost[at]!) at = id;
      open.delete(at);
      if (cost[at]! >= bestCost) break;
      if (ends.has(at) && cost[at]! + nodes[at]!.distanceTo(to) < bestCost) {
        bestCost = cost[at]! + nodes[at]!.distanceTo(to);
        best = at;
      }
      for (const next of links[at]!) {
        const c = cost[at]! + nodes[at]!.distanceTo(nodes[next]!);
        if (c < cost[next]!) {
          cost[next] = c;
          back[next] = at;
          open.add(next);
        }
      }
    }
    if (best < 0) return null;
    const path = [to.clone()];
    for (let at = best; at >= 0; at = back[at]!) path.unshift(nodes[at]!.clone());
    // no doubling back to a way point that can be walked straight past
    while (path.length > 1 && planStraightWalk(world, from, path[1]!)) path.shift();
    return path;
  };
}
