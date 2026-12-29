import type { Vec3Tuple } from './coords.ts';

export const STATUSES = ['documented', 'debated', 'legend'] as const;
export const CONFIDENCES = ['measured', 'derived', 'approximate'] as const;

export interface Stop { id: string; title: string; position: Vec3Tuple; lookAt: Vec3Tuple; order: number }
export interface Source { title: string; url: string }
export interface Highlight {
  id: string; title: string; position: Vec3Tuple; stopId: string; summary: string; body: string;
  status: (typeof STATUSES)[number];
  confidence: (typeof CONFIDENCES)[number];
  sources: Source[];
  /** How far away, in metres, the marker is visible and clickable. */
  range: number;
}
export const DEFAULT_RANGE = 18;
export const MAX_RANGE = 400;
export interface Footprint { id: string; label: string; polygon: [number, number][] }
export interface Tour {
  spawn: { position: Vec3Tuple; lookAt: Vec3Tuple };
  stops: Stop[];
  highlights: Highlight[];
  map: { bounds: { minX: number; maxX: number; minY: number; maxY: number }; footprints: Footprint[] };
}

export class TourError extends Error {}

function fail(path: string, expected: string): never {
  throw new TourError(`tour.json: ${path} must be ${expected}`);
}
function object(v: unknown, path: string): Record<string, unknown> {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) fail(path, 'an object');
  return v as Record<string, unknown>;
}
function array(v: unknown, path: string): unknown[] {
  if (!Array.isArray(v)) fail(path, 'an array');
  return v;
}
function string(v: unknown, path: string): string {
  if (typeof v !== 'string') fail(path, 'a string');
  return v;
}
function id(v: unknown, path: string): string {
  if (typeof v !== 'string' || v === '') fail(path, 'a non-empty string');
  return v;
}
function number(v: unknown, path: string): number {
  if (typeof v !== 'number' || !Number.isFinite(v)) fail(path, 'a finite number');
  return v;
}
function tuple(v: unknown, path: string, length: number): number[] {
  const a = array(v, path);
  if (a.length !== length) fail(path, `${length} numbers`);
  return a.map((n, i) => number(n, `${path}[${i}]`));
}
const vec3 = (v: unknown, path: string) => tuple(v, path, 3) as Vec3Tuple;
/** Absent means the default; anything present must be a usable distance. */
function range(v: unknown, path: string): number {
  if (v === undefined) return DEFAULT_RANGE;
  if (typeof v !== 'number' || !(v > 0 && v <= MAX_RANGE)) fail(path, `a number above 0 and at most ${MAX_RANGE}`);
  return v;
}
function oneOf<T extends string>(v: unknown, path: string, allowed: readonly T[]): T {
  if (!allowed.includes(v as T)) fail(path, `one of ${allowed.join(' | ')}`);
  return v as T;
}
function unique(items: { id: string }[], path: string): void {
  const seen = new Set<string>();
  for (const item of items) {
    if (seen.has(item.id)) throw new TourError(`tour.json: ${path} has duplicate id "${item.id}"`);
    seen.add(item.id);
  }
}

/** Checks untrusted JSON against the contract in docs/PLAN.md. Stops come back sorted by order. */
export function validateTour(input: unknown): Tour {
  const root = object(input, 'the top level');
  const spawn = object(root.spawn, 'spawn');

  const stops: Stop[] = array(root.stops, 'stops').map((raw, i) => {
    const p = `stops[${i}]`;
    const s = object(raw, p);
    return {
      id: id(s.id, `${p}.id`),
      title: string(s.title, `${p}.title`),
      position: vec3(s.position, `${p}.position`),
      lookAt: vec3(s.lookAt, `${p}.lookAt`),
      order: number(s.order, `${p}.order`),
    };
  });
  if (stops.length === 0) fail('stops', 'a non-empty array');
  unique(stops, 'stops');
  const stopIds = new Set(stops.map((s) => s.id));

  const highlights: Highlight[] = array(root.highlights, 'highlights').map((raw, i) => {
    const p = `highlights[${i}]`;
    const h = object(raw, p);
    const stopId = id(h.stopId, `${p}.stopId`);
    if (!stopIds.has(stopId)) fail(`${p}.stopId`, `the id of a stop (got "${stopId}")`);
    return {
      id: id(h.id, `${p}.id`),
      title: string(h.title, `${p}.title`),
      position: vec3(h.position, `${p}.position`),
      stopId,
      summary: string(h.summary, `${p}.summary`),
      body: string(h.body, `${p}.body`),
      status: oneOf(h.status, `${p}.status`, STATUSES),
      confidence: oneOf(h.confidence, `${p}.confidence`, CONFIDENCES),
      range: range(h.range, `${p}.range`),
      sources: array(h.sources, `${p}.sources`).map((rs, j) => {
        const s = object(rs, `${p}.sources[${j}]`);
        return { title: string(s.title, `${p}.sources[${j}].title`), url: string(s.url, `${p}.sources[${j}].url`) };
      }),
    };
  });
  unique(highlights, 'highlights');

  const map = object(root.map, 'map');
  const b = object(map.bounds, 'map.bounds');
  const bounds = {
    minX: number(b.minX, 'map.bounds.minX'), maxX: number(b.maxX, 'map.bounds.maxX'),
    minY: number(b.minY, 'map.bounds.minY'), maxY: number(b.maxY, 'map.bounds.maxY'),
  };
  if (bounds.maxX <= bounds.minX || bounds.maxY <= bounds.minY) fail('map.bounds', 'non-empty (max greater than min)');
  const footprints: Footprint[] = array(map.footprints, 'map.footprints').map((raw, i) => {
    const p = `map.footprints[${i}]`;
    const f = object(raw, p);
    const polygon = array(f.polygon, `${p}.polygon`).map((pt, j) => tuple(pt, `${p}.polygon[${j}]`, 2) as [number, number]);
    if (polygon.length < 3) fail(`${p}.polygon`, 'at least 3 points');
    return { id: id(f.id, `${p}.id`), label: string(f.label, `${p}.label`), polygon };
  });

  return {
    spawn: { position: vec3(spawn.position, 'spawn.position'), lookAt: vec3(spawn.lookAt, 'spawn.lookAt') },
    stops: stops.sort((a, z) => a.order - z.order),
    highlights,
    map: { bounds, footprints },
  };
}

/** Returns the URL only if it is absolute http(s); anything else must not become a link. */
export function safeHttpUrl(value: string): string | null {
  try {
    const url = new URL(value);
    return url.protocol === 'http:' || url.protocol === 'https:' ? url.href : null;
  } catch {
    return null;
  }
}
