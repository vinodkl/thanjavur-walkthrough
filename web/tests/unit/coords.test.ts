import { describe, expect, it } from 'vitest';
import { blenderToThree, headingDegrees, threeToBlender, yawTowards } from '../../src/coords.ts';

describe('coordinates', () => {
  it('maps Blender [x, y, z] to three [x, z, -y] and back', () => {
    expect(blenderToThree([1, 2, 3])).toEqual([1, 3, -2]);
    expect(threeToBlender(blenderToThree([4, -5, 6]))).toEqual([4, -5, 6]);
  });
  it('does not produce negative zero', () => {
    expect(blenderToThree([1, 0, 0])).toEqual([1, 0, 0]);
  });
  it('reports compass headings: east is +X, north is -Z', () => {
    const origin = { x: 0, z: 0 };
    expect(headingDegrees(yawTowards(origin, { x: 0, z: -1 }))).toBeCloseTo(0);
    expect(headingDegrees(yawTowards(origin, { x: 1, z: 0 }))).toBeCloseTo(90);
    expect(headingDegrees(yawTowards(origin, { x: -1, z: 0 }))).toBeCloseTo(270);
  });
});
