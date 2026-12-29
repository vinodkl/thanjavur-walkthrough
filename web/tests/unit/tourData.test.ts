import { describe, expect, it } from 'vitest';
import { safeHttpUrl, validateTour } from '../../src/tourData.ts';

const valid = () => ({
  spawn: { position: [0, 0, 0], lookAt: [1, 0, 0] },
  stops: [
    { id: 'b', title: 'B', position: [1, 0, 0], lookAt: [0, 0, 0], order: 2 },
    { id: 'a', title: 'A', position: [0, 0, 0], lookAt: [1, 0, 0], order: 1 },
  ],
  highlights: [
    { id: 'h', title: 'H', position: [0, 0, 1], stopId: 'a', summary: 's', body: 'b', status: 'debated', confidence: 'derived', sources: [{ title: 't', url: 'https://example.com' }] },
  ],
  map: { bounds: { minX: -1, maxX: 1, minY: -1, maxY: 1 }, footprints: [{ id: 'f', label: 'F', polygon: [[0, 0], [1, 0], [1, 1]] }] },
});

type Mutable = ReturnType<typeof valid> & Record<string, any>;
const broken = (change: (t: Mutable) => void) => {
  const t = valid() as Mutable;
  change(t);
  return () => validateTour(t);
};

describe('tour.json validation', () => {
  it('accepts a contract-shaped tour and sorts stops by order', () => {
    expect(validateTour(valid()).stops.map((s) => s.id)).toEqual(['a', 'b']);
  });
  it.each<[string, (t: Mutable) => void, RegExp]>([
    ['missing spawn', (t) => delete (t as Record<string, unknown>).spawn, /spawn must be an object/],
    ['short vector', (t) => (t.spawn.position = [0, 0]), /spawn\.position must be 3 numbers/],
    ['string coordinate', (t) => ((t.stops[0] as any).position = [0, '1', 0]), /position\[1\] must be a finite number/],
    ['no stops', (t) => (t.stops = []), /stops must be a non-empty array/],
    ['duplicate stop id', (t) => (t.stops[1]!.id = 'b'), /duplicate id "b"/],
    ['unknown stopId', (t) => (t.highlights[0]!.stopId = 'zz'), /stopId must be the id of a stop/],
    ['bad status', (t) => (t.highlights[0]!.status = 'true'), /status must be one of/],
    ['bad confidence', (t) => (t.highlights[0]!.confidence = 'sure'), /confidence must be one of/],
    ['empty bounds', (t) => (t.map.bounds.maxX = -1), /map\.bounds/],
    ['two-point polygon', (t) => t.map.footprints[0]!.polygon.pop(), /at least 3 points/],
  ])('rejects %s', (_name, change, message) => {
    expect(broken(change)).toThrow(message);
  });
  it('rejects non-objects', () => {
    expect(() => validateTour(null)).toThrow(/top level/);
    expect(() => validateTour([])).toThrow(/top level/);
  });
});

describe('source links', () => {
  it('allows only absolute http and https', () => {
    expect(safeHttpUrl('https://example.com/a')).toBe('https://example.com/a');
    expect(safeHttpUrl('http://example.com')).toBe('http://example.com/');
    for (const bad of ['javascript:alert(1)', ' JavaScript:alert(1)', 'data:text/html,x', 'file:///etc/passwd', '/relative', '']) {
      expect(safeHttpUrl(bad)).toBeNull();
    }
  });
});

describe('highlight range', () => {
  const withRange = (value: unknown) => broken((t) => ((t.highlights[0] as any).range = value));

  it('defaults to 18 m', () => {
    expect(validateTour(valid()).highlights[0]!.range).toBe(18);
  });
  it.each([0.5, 80, 400])('accepts %s', (value) => {
    expect(withRange(value)().highlights[0]!.range).toBe(value);
  });
  it.each([0, -1, 400.1, Infinity, NaN, '80', null])('rejects %s', (value) => {
    expect(withRange(value)).toThrow(/highlights\[0\]\.range must be a number above 0 and at most 400/);
  });
});
