/** Blender (+X east, +Y north, +Z up) to glTF / three.js (+X east, -Z north, +Y up), and back. */
export type Vec3Tuple = [number, number, number];

export function blenderToThree([x, y, z]: Vec3Tuple): Vec3Tuple {
  return [x, z, 0 - y];
}

export function threeToBlender([x, y, z]: Vec3Tuple): Vec3Tuple {
  return [x, 0 - z, y];
}

/** Camera yaw (radians, rotation about +Y, 0 = facing -Z) that faces from one three.js point to another. */
export function yawTowards(from: { x: number; z: number }, to: { x: number; z: number }): number {
  return Math.atan2(-(to.x - from.x), -(to.z - from.z));
}

/** Compass heading in degrees (0 = north, 90 = east) for a camera yaw. */
export function headingDegrees(yaw: number): number {
  return ((((-yaw * 180) / Math.PI) % 360) + 360) % 360;
}
