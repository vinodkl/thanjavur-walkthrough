import {
  Data3DTexture,
  DataTexture,
  LinearFilter,
  LinearMipmapLinearFilter,
  MathUtils,
  Mesh,
  MeshStandardMaterial,
  RepeatWrapping,
  ShaderChunk,
  Texture,
  TextureLoader,
  type Group,
  type WebGLRenderer,
} from 'three';
import { InstancedMesh } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { CollisionWorld } from './collision.ts';
import { QUALITY } from './quality.ts';
import { validateTour, type Tour } from './tourData.ts';

// The only asset paths the viewer knows. Replacing these files is all it takes to change the temple.
const PATHS = {
  temple: QUALITY === 'light' ? 'models/temple-light.glb' : 'models/temple.glb',
  collision: 'models/collision.glb',
  tour: 'data/tour.json',
};

async function fetchFile(path: string): Promise<Response> {
  let response: Response;
  try {
    response = await fetch(import.meta.env.BASE_URL + path, { cache: 'no-cache' });
  } catch {
    throw new Error(`${path}: could not be fetched (is the server running?)`);
  }
  if (!response.ok) throw new Error(`${path}: missing (HTTP ${response.status})`);
  return response;
}

async function loadTour(): Promise<Tour> {
  const text = await (await fetchFile(PATHS.tour)).text();
  let json: unknown;
  try {
    json = JSON.parse(text);
  } catch (error) {
    throw new Error(`${PATHS.tour}: not valid JSON (${(error as Error).message})`);
  }
  return validateTour(json);
}

/** The body of a response, telling how far it has got (0 to 1) on the way. */
async function readWithProgress(response: Response, progress?: (done: number) => void): Promise<ArrayBuffer> {
  const length = Number(response.headers.get('Content-Length'));
  if (!progress || !length || !response.body) return response.arrayBuffer();
  const reader = response.body.getReader();
  const parts: Uint8Array<ArrayBuffer>[] = [];
  let got = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    got += value.length;
    progress(Math.min(1, got / length));
  }
  return new Blob(parts).arrayBuffer();
}

async function loadModel(loader: GLTFLoader, path: string, progress?: (done: number) => void): Promise<Group> {
  const data = await readWithProgress(await fetchFile(path), progress);
  if (data.byteLength < 12 || new DataView(data).getUint32(0, true) !== 0x46546c67) {
    throw new Error(`${path}: not a binary glTF (.glb) file`);
  }
  try {
    return (await loader.parseAsync(data, import.meta.env.BASE_URL + path.replace(/[^/]+$/, ''))).scene;
  } catch (error) {
    throw new Error(`${path}: could not be read (${(error as Error).message})`);
  }
}

/** What blender/lib/surface.py puts on a material: effects too large or too irregular to live in a tile. */
interface Surface {
  blocks?: [number, number, number, number]; // course height min, max, block length min, max (metres)
  joint?: number;
  jointWidth?: number;
  edge?: number;
  tint?: number;
  drift?: number;
  driftSize?: number;
  patch?: number;
  stain?: number;
  dust?: number;
  gloss?: number;
  sculpt?: number; // dark polished stone, see SCULPT
  pave?: number; // brick or flag paving, see GROUND
  meadow?: number;
  inscribe?: number;
}

const NOISE = /* glsl */ `
varying vec3 vSurfacePos;
varying vec3 vSurfaceNormal;
varying vec2 vMarks;
float surfaceHash(vec3 p) {
  p = fract(p * 0.3183099 + vec3(0.11, 0.17, 0.13));
  p *= 17.0;
  return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}
// Value noise read from a small repeating 3-D texture, four independent values to a read. Reads are the main cost
// of the surface shader, so one is shared wherever two effects work at about the same size.
uniform highp sampler3D sculptMap;
vec4 surfaceNoise4(vec3 p) {
  vec3 i = floor(p), f = fract(p);
  return textureLod(sculptMap, (i + f * f * (3.0 - 2.0 * f) + 0.5) / 64.0, 0.0);
}
float surfaceNoise(vec3 p) { return surfaceNoise4(p).r; }
// Cell boundaries every "size" metres, each moved by up to half of "jitter": returns (cell, start, end).
vec3 surfaceCell(float x, float size, float jitter, float seed) {
  float k = floor(x / size);
  float lo = k * size + (surfaceHash(vec3(k, seed, 3.0)) - 0.5) * jitter;
  float hi = (k + 1.0) * size + (surfaceHash(vec3(k + 1.0, seed, 3.0)) - 0.5) * jitter;
  if (x < lo) {
    hi = lo;
    k -= 1.0;
    lo = k * size + (surfaceHash(vec3(k, seed, 3.0)) - 0.5) * jitter;
  } else if (x >= hi) {
    lo = hi;
    k += 1.0;
    hi = (k + 1.0) * size + (surfaceHash(vec3(k + 1.0, seed, 3.0)) - 0.5) * jitter;
  }
  return vec3(k, lo, hi);
}
`;

// Dark carved stone without a texture: everything comes from 3-D noise at the world position, so there is nothing
// to seam or stretch. Each size fades out before it gets smaller than a pixel. vMarks.x: 1 groove, -1 ridge.
const SCULPT = /* glsl */ `
float sculptFade(float size, float pixel) { return 1.0 - smoothstep(0.45, 1.3, pixel / size); }
float sculptNoise(vec3 p, float size) {
  // turned, so that the noise grid never lines up with a face
  vec3 q = mat3(0.80, 0.36, -0.48, -0.60, 0.48, -0.64, 0.0, 0.80, 0.60) * p / size;
  vec3 i = floor(q), f = q - i;
  return textureLod(sculptMap, (i + f * f * (3.0 - 2.0 * f) + 0.5) / 64.0, 0.0).r - 0.5;
}
// Small round holes, one in some cells: 1 at the middle, 0 outside.
float sculptPits(vec3 p, float size, float share) {
  vec3 q = p / size, cell = floor(q);
  if (texelFetch(sculptMap, ivec3(mod(cell, 64.0)), 0).r > share) return 0.0;
  vec3 at = 0.3 + 0.4 * vec3(surfaceHash(cell + 1.0), surfaceHash(cell + 2.0), surfaceHash(cell + 3.0));
  return 1.0 - smoothstep(0.12, 0.3, length(q - cell - at));
}
float sculptHeight(vec3 p, float pixel) {
  return sculptNoise(p, 0.012) * 0.0007 * sculptFade(0.012, pixel) + sculptNoise(p, 0.05) * 0.0018 * sculptFade(0.05, pixel)
    - sculptPits(p + 0.012 * sculptNoise(p, 0.02), 0.05, 0.07) * 0.0025 * sculptFade(0.018, pixel);
}
`;

const STREAK_WIDTH = QUALITY === 'light' ? 2048 : 4096;
const STREAK_HEIGHT = QUALITY === 'light' ? 64 : 128;
const STREAK_PERIOD = 40.96; // metres before the pattern repeats; each ledge starts at its own place in it
const STREAK_REACH = 2.6; // the longest run, metres

// Ground drawn from world position: q = metres on the floor. Returns the colour; bump gets the slope of the
// surface (world axes) and rough the roughness.
const GROUND = /* glsl */ `
float groundNoise(vec2 q) { return surfaceNoise(vec3(q.x, 0.37, q.y)); }
float groundHash(vec2 c, float seed) { return surfaceHash(vec3(mod(c.x, 289.0), seed, mod(c.y, 289.0))); }
#ifdef SURFACE_PAVE
vec3 groundPave(vec2 world, float pixel, out vec3 bump, out float rough) {
  bool brick = SURFACE_PAVE < 1.5;
  vec2 q = SURFACE_PAVE > 2.5 ? world.yx : world; // flags lie across their walk
  float wobble = (groundNoise(q * 2.3) - 0.5) * (brick ? 0.008 : 0.025);
  vec2 cell, lo, hi, at = q + wobble;
  if (brick) {
    float row = floor(at.y / 0.115);
    float x = at.x + 0.113 * mod(row, 2.0) + (groundHash(vec2(row, 1.0), 2.0) - 0.5) * 0.07;
    float k = floor(x / 0.226);
    cell = vec2(k, row);
    lo = vec2(x - k * 0.226, at.y - row * 0.115);
    hi = vec2(0.226, 0.115) - lo;
  } else {
    vec3 column = surfaceCell(at.x, 0.5, 0.22, 7.0);
    float y = at.y + groundHash(vec2(column.x, 2.0), 3.0) * 3.0;
    vec3 slab = surfaceCell(y, 1.0, 0.55, column.x);
    cell = vec2(column.x, slab.x);
    lo = vec2(at.x - column.y, y - slab.y);
    hi = vec2(column.z - at.x, slab.z - y);
  }
  float dx = min(lo.x, hi.x), dy = min(lo.y, hi.y), edge = min(dx, dy);
  float size = brick ? 0.115 : 0.4;
  float detail = 1.0 - smoothstep(0.3, 1.1, pixel / size);
  float kind = groundHash(cell, 11.0), value = groundHash(cell, 17.0);
  vec3 tone = brick ? vec3(0.91 + 0.19 * value) : vec3(0.86 + 0.3 * value);
  if (brick) {
    tone *= kind < 0.08 ? vec3(0.76, 0.75, 0.77) : kind < 0.18 ? vec3(1.07, 0.95, 0.89)
      : kind < 0.28 ? vec3(1.12) : vec3(1.0);
  } else {
    tone *= kind < 0.18 ? vec3(0.76, 0.77, 0.8) : kind < 0.34 ? vec3(1.1, 0.98, 0.9)
      : kind < 0.46 ? vec3(1.14, 1.14, 1.12) : vec3(1.0);
  }
  vec3 colour = diffuse * mix(vec3(0.99), tone, detail);
  // grain of fired clay or of granite
  float fine = 1.0 - smoothstep(0.4, 1.2, pixel / 0.014);
  colour *= 1.0 + (groundNoise(q * 70.0) - 0.5) * (brick ? 0.3 : 0.55) * fine
    + (groundNoise(q * 17.0) - 0.5) * 0.22 * (1.0 - smoothstep(0.4, 1.2, pixel / 0.06));
  // broad wear, damp and dirt: several sizes, none tied to the bond
  vec2 turned = mat2(0.8, 0.6, -0.6, 0.8) * q;
  float wide = groundNoise(turned * 0.13) * 0.65 + groundNoise(turned * 0.57) * 0.35;
  float mid = groundNoise(turned * 1.4 + 31.0) * 0.7 + groundNoise(turned * 4.3) * 0.3;
  colour *= mix(vec3(1.0), vec3(0.72, 0.68, 0.67), smoothstep(0.54, 0.72, wide));
  colour *= mix(vec3(1.0), vec3(1.16, 1.14, 1.1), smoothstep(0.44, 0.24, wide));
  colour *= 1.0 + (mid - 0.5) * 0.26;
  float dust = smoothstep(0.5, 0.78, groundNoise(turned * 0.36 + 57.0) * 0.7 + groundNoise(turned * 2.9) * 0.3);
  vec3 sand = vec3(0.36, 0.27, 0.18);
  colour = mix(colour, sand, dust * 0.35);
  float half_ = brick ? 0.0033 : 0.005;
  float joint = clamp((half_ - edge) / pixel + 0.5, 0.0, 1.0) * min(1.0, 2.0 * half_ / pixel);
  vec3 fill = brick ? mix(vec3(0.3, 0.23, 0.16), vec3(0.09, 0.065, 0.045), smoothstep(0.35, 0.7, mid))
    : vec3(0.11, 0.085, 0.062);
  colour = mix(colour, fill, joint * 0.85);
  // rounded arrises and each piece bedded a little out of level
  float bevel = (1.0 - smoothstep(half_, half_ + 0.012, edge)) * detail;
  vec2 slope = bevel * (dx < dy ? vec2(lo.x < hi.x ? -0.35 : 0.35, 0.0) : vec2(0.0, lo.y < hi.y ? -0.35 : 0.35));
  slope += (vec2(groundHash(cell, 23.0), groundHash(cell, 29.0)) - 0.5) * 0.07 * detail;
  if (SURFACE_PAVE > 2.5) slope = slope.yx;
  bump = vec3(slope.x, 0.0, slope.y);
  rough = (brick ? 0.88 : 0.72) + (mid - 0.5) * 0.2 - smoothstep(0.55, 0.75, wide) * 0.08;
  return colour;
}
#endif
#ifdef SURFACE_MEADOW
vec3 groundMeadow(vec2 q, float pixel, float blade) {
  vec2 turned = mat2(0.8, 0.6, -0.6, 0.8) * q;
  float wide = groundNoise(turned * 0.11) * 0.6 + groundNoise(turned * 0.43) * 0.4;
  float mid = groundNoise(turned * 1.3 + 9.0) * 0.6 + groundNoise(turned * 3.7) * 0.4;
  float near = 1.0 - smoothstep(0.4, 1.2, pixel / 0.04);
  float tuft = groundNoise(turned * 23.0) * near + 0.5 * (1.0 - near);
  float speck = groundNoise(turned * 71.0) * (1.0 - smoothstep(0.4, 1.2, pixel / 0.015)) - 0.5 * (1.0 - smoothstep(0.4, 1.2, pixel / 0.015));
  vec3 green = mix(vec3(0.075, 0.115, 0.03), vec3(0.15, 0.2, 0.06), mid);
  vec3 straw = vec3(0.29, 0.21, 0.085), earth = mix(vec3(0.3, 0.16, 0.09), vec3(0.4, 0.27, 0.17), mid);
  vec3 colour = mix(green, straw, smoothstep(0.47, 0.64, groundNoise(turned * 0.27 + 71.0) * 0.6 + mid * 0.25 + tuft * 0.15));
  // more bare on the south side (world z > 0)
  float bare = smoothstep(0.6, 0.72, wide * 0.6 + mid * 0.25 + tuft * 0.15 + (q.y > 30.0 ? 0.07 : 0.0));
  colour = mix(colour, earth, bare * (1.0 - blade));
  float clump = groundNoise(turned * 7.0 + 5.0) * (1.0 - smoothstep(0.4, 1.2, pixel / 0.14)) + 0.5 * smoothstep(0.4, 1.2, pixel / 0.14);
  colour *= (0.62 + 0.76 * tuft + 0.8 * speck) * (0.76 + 0.48 * clump);
  if (float(SURFACE_MEADOW) > 1.5) { // fort yard and beyond: mostly red-brown earth, grass only in patches (ye004)
    vec3 red = mix(vec3(0.27, 0.115, 0.055), vec3(0.4, 0.2, 0.105), mid) * (0.86 + 0.28 * tuft + 0.4 * speck);
    float open_ = smoothstep(0.4, 0.62, groundNoise(turned * 0.07 + 13.0) * 0.55 + mid * 0.3 + tuft * 0.15);
    colour = mix(red, colour, (1.0 - open_) * 0.85);
  }
  return colour * (1.0 + blade * 0.35);
}
#endif
#ifdef SURFACE_INSCRIBE
uniform sampler2D inscriptionMap;
// Depth of the lettering (0..1). The atlas is 8 rows of 2048 x 128 cut from a photo; rows and starting points
// are picked at random so that no run repeats.
float groundWriting(vec3 p, vec3 n, float down, float height) {
  float margin = 0.035, rows = max(1.0, floor((height - 2.0 * margin) / 0.096));
  float pitch = (height - 2.0 * margin) / rows;
  float r = (down - margin) / pitch, row = floor(r);
  float u = (p.x * n.z - p.z * n.x) / length(n.xz); // runs to the reader's right
  float width = pitch * 16.0;
  float plane = floor(dot(p.xz, n.xz) * 2.0 + 0.5);
  float x = u / width + surfaceHash(vec3(row, plane, 5.0));
  float pick = floor(surfaceHash(vec3(floor(x), row, plane)) * 8.0);
  vec2 uv = vec2(fract(x), 1.0 - (pick + fract(r)) / 8.0);
  vec2 sx = vec2(dFdx(u) / width, -dFdx(down) / pitch / 8.0), sy = vec2(dFdy(u) / width, -dFdy(down) / pitch / 8.0);
  float ink = textureGrad(inscriptionMap, uv, sx, sy).r;
  return ink * step(0.0, r) * step(r, rows) * step(0.3, height);
}
#endif
`;

// Water streaks are drawn once into a texture (see streakTexture): r short runs below a ledge, g broad long ones,
// b seepage from a bed joint. x = metres along the wall, down = metres below the source, id = which ledge or joint.
const STREAK = /* glsl */ `
uniform sampler2D streakMap;
vec3 surfaceStreaks(float x, float down, vec2 id, float pixel) {
  vec2 uv = vec2(x / ${STREAK_PERIOD.toFixed(2)} + surfaceHash(vec3(id, 9.0)), down / ${STREAK_REACH.toFixed(2)});
  return textureLod(streakMap, uv, log2(max(pixel / ${(STREAK_PERIOD / STREAK_WIDTH).toFixed(4)}, 1.0))).rgb;
}
`;

// Runs after the colour texture is applied. blockShift moves the scan by a different amount on every block.
const SHADE = /* glsl */ `
vec2 blockShift = vec2(0.0);
float surfaceRough = 0.0;
vec3 surfaceBump = vec3(0.0);
#ifdef USE_MAP
  vec2 surfaceDx = dFdx(vMapUv), surfaceDy = dFdy(vMapUv);
#endif
{
  vec3 p = vSurfacePos;
  vec3 n = normalize(vSurfaceNormal);
  float upright = 1.0 - smoothstep(0.55, 0.75, abs(n.y));
  bool wall = abs(n.y) < 0.65;
  bool faceX = abs(n.x) > abs(n.z);
  float along = wall ? (faceX ? p.z : p.x) : p.x;
  float plane = wall ? (faceX ? p.x : p.z) : p.y;
  float pixel = max(length(fwidth(p)), 1e-4);
  vec4 coarse = surfaceNoise4(p * 0.35), fine = surfaceNoise4(p * 2.2);
  float broad = coarse.r * 0.65 + fine.r * 0.35;
  float joints = 0.0;
  float seep = 0.0;
  vec3 tint = vec3(1.0);

  #ifdef SURFACE_BLOCKS
  if (!(wall && vMarks.y > 0.5)) { // a pillar is one stone
    vec4 range = SURFACE_BLOCKS;
    vec2 size = 0.5 * (range.xz + range.yw), jitter = 0.5 * (range.yw - range.xz);
    if (!wall) { size *= vec2(1.6, 1.3); jitter *= 1.4; }
    float seed = floor(plane * 2.0 + 0.5);
    float up = wall ? p.y : p.z;
    vec3 course = surfaceCell(up, size.x, jitter.x, 1.0);
    float x = along + surfaceHash(vec3(course.x, seed, 5.0)) * size.y;
    vec3 block = surfaceCell(x, size.y, jitter.y, course.x);
    vec3 id = vec3(block.x, course.x, seed);
    float kind = surfaceHash(id);
    // honey, pink-brown and dark grey beside the plain stone; floors are worn more even
    vec3 hue = kind < 0.24 ? vec3(1.2, 1.13, 0.92) : kind < 0.4 ? vec3(1.07, 0.93, 0.92)
      : kind < 0.58 ? vec3(0.66, 0.74, 0.84) : kind < 0.72 ? vec3(1.14, 1.16, 1.14) : vec3(0.96, 0.97, 0.98);
    hue *= 0.86 + 0.28 * surfaceHash(id + 7.0);
    float detail = 1.0 - smoothstep(0.35, 1.1, pixel / min(size.x, size.y));
    tint = mix(vec3(1.0), hue, float(SURFACE_TINT) * detail * (wall ? 1.0 : 0.55));
    blockShift = vec2(surfaceHash(id + 11.0), surfaceHash(id + 13.0));
    float d = min(min(up - course.y, course.z - up), min(x - block.y, block.z - x));
    float half_ = 0.5 * float(SURFACE_JOINT_WIDTH);
    joints = clamp((half_ - d) / pixel + 0.5, 0.0, 1.0) * min(1.0, 2.0 * half_ / pixel) * float(SURFACE_JOINT);
    // worn arrises: a slightly darker margin round each block
    joints = max(joints, (1.0 - smoothstep(0.0, 0.05, d)) * float(SURFACE_EDGE) * detail);
    // now and then water comes out of a bed joint and marks the stone below it
    float drop = course.z - up;
    if (wall && upright > 0.0 && drop < 0.75) seep = surfaceStreaks(x + (fine.b - 0.5) * 0.04, drop, vec2(course.x, seed), pixel).b;
  }
  #endif

  // Whole areas of wall drift between honey, pink-brown and grey-brown.
  if (float(SURFACE_DRIFT) > 0.0) {
    vec4 areas = surfaceNoise4(p / float(SURFACE_DRIFT_SIZE) + 17.0);
    float warm = areas.r, grey = areas.g;
    vec3 drift = mix(vec3(1.0), vec3(1.17, 1.08, 0.88), smoothstep(0.48, 0.8, warm));
    drift = mix(drift, vec3(1.06, 0.92, 0.91), smoothstep(0.52, 0.2, warm));
    drift = mix(drift, vec3(0.8, 0.84, 0.88), smoothstep(0.5, 0.82, grey));
    tint *= mix(vec3(1.0), drift, float(SURFACE_DRIFT));
  }

  #ifdef USE_MAP
    // The texture was sampled unshifted by the stock chunk; swap that sample for the shifted one.
    diffuseColor.rgb = diffuse * textureGrad(map, vMapUv + blockShift, surfaceDx, surfaceDy).rgb;
  #endif
  diffuseColor.rgb *= tint * (1.0 + (broad - 0.5) * float(SURFACE_PATCH)) * (1.0 - joints);
  surfaceRough = (fine.g - 0.5) * float(SURFACE_GLOSS) + joints * 0.2;

  // Staining: a dark band under ledges and copings, runs below them, and grime on high ledge tops.
  float below = vMarks.x;
  vec4 run = surfaceNoise4(vec3(along * 2.5, p.y * 2.8, plane));
  float ragged = run.r;
  float stain = seep * 0.6;
  if (below < 9.0) {
    float ledge = floor((p.y + below) * 8.0 + 0.5);
    float wander = (run.g - 0.5) * 0.09 + (fine.a - 0.5) * 0.03;
    vec2 id = vec2(ledge, floor(plane * 3.0 + 0.5));
    // a damp line under the ledge, present only along some stretches
    float damp = smoothstep(0.42, 0.72, coarse.b);
    stain += smoothstep(0.24, 0.0, below + (ragged - 0.5) * 0.3) * (0.1 + 0.6 * damp);
    // thin short runs, and a few broad long ones
    if (upright > 0.0 && below < 2.6) {
      vec2 runs = surfaceStreaks(along + wander, below, id, pixel).rg;
      stain += runs.r * 0.76 + runs.g * 0.86;
    }
  }
  stain *= upright * (0.75 + 0.5 * ragged);
  stain += smoothstep(0.7, 0.9, n.y) * smoothstep(2.5, 4.5, p.y) * (0.25 + 0.6 * broad);
  stain = clamp(stain * float(SURFACE_STAIN), 0.0, 0.85);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(0.3, 0.29, 0.29), stain);
  float dust = upright * smoothstep(0.42, 0.0, p.y + (ragged - 0.5) * 0.2) * float(SURFACE_DUST);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.33, 0.21, 0.12), dust);

  #ifdef SURFACE_PAVE
  if (n.y > 0.7) {
    float rough;
    diffuseColor.rgb = groundPave(p.xz, pixel, surfaceBump, rough);
    surfaceRough = rough - roughness;
  }
  #endif
  #ifdef SURFACE_MEADOW
  diffuseColor.rgb = groundMeadow(p.xz + p.y * 3.0, pixel, 1.0 - step(0.7, n.y));
  #endif
  #ifdef SURFACE_INSCRIBE
  if (upright > 0.5 && vMarks.y < -0.3) {
    float ink = groundWriting(p, n, vMarks.x, -vMarks.y);
    diffuseColor.rgb *= 1.0 - 0.52 * ink;
    surfaceRough += 0.1 * ink;
    vec3 dpx = dFdx(p), dpy = dFdy(p), r1 = cross(dpy, n), r2 = cross(n, dpx);
    float det = dot(dpx, r1), depth = -0.004 * ink;
    if (abs(det) > 1e-12) surfaceBump += (dFdx(depth) * r1 + dFdy(depth) * r2) / det;
  }
  #endif

  #ifdef SURFACE_SCULPT
  {
    float grain = sculptNoise(p, 0.007) * sculptFade(0.007, pixel);
    float speck = sculptNoise(p + 7.0, 0.018) * sculptFade(0.018, pixel);
    float pale = smoothstep(0.2, 0.36, sculptNoise(p + 31.0, 0.011)) * sculptFade(0.011, pixel);
    float pits = sculptPits(p + 0.012 * sculptNoise(p, 0.02), 0.05, 0.07) * sculptFade(0.018, pixel);
    float mottle = sculptNoise(p, 0.11) * 0.55 + sculptNoise(p, 0.37) * 0.6;
    float warm = smoothstep(-0.02, 0.3, sculptNoise(p + 3.0, 0.75) + 0.45 * sculptNoise(p + 9.0, 0.2));
    float hollow = smoothstep(0.08, 0.6, vMarks.x + 0.5 * sculptNoise(p, 0.06));
    float ridge = smoothstep(0.02, 0.45, -vMarks.x);
    // worn smooth where hands and weather reach: ridges, and broad patches of the upper surfaces
    float worn = clamp(ridge * 0.8 + smoothstep(-0.05, 0.3, sculptNoise(p + 23.0, 0.6)) * (0.45 + 0.4 * n.y), 0.0, 1.0);

    diffuseColor.rgb *= (0.9 + grain * 0.36 + speck * 0.2 + mottle * 0.5);
    diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.45, 1.13, 0.82), warm * 0.8);
    diffuseColor.rgb += pale * 0.022;
    diffuseColor.rgb *= (1.0 - 0.3 * pits) * (1.0 + 0.16 * ridge);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.15, 0.115, 0.082) * (1.0 + grain), hollow * 0.62);

    float rough = 0.6 - 0.22 * worn + sculptNoise(p, 0.16) * 0.14 + grain * 0.18 + pits * 0.3;
    surfaceRough += mix(rough, 0.95, hollow) - roughness;
    float e = 0.002, here = sculptHeight(p, pixel);
    surfaceBump = vec3(sculptHeight(p + vec3(e, 0.0, 0.0), pixel), sculptHeight(p + vec3(0.0, e, 0.0), pixel),
      sculptHeight(p + vec3(0.0, 0.0, e), pixel)) - here;
    surfaceBump = (surfaceBump - n * dot(surfaceBump, n)) / e;
  }
  #endif
}
`;

/** 64 x 64 x 64 random values for the noise of the stone surfaces. */
function noiseTexture(): Data3DTexture {
  const data = new Uint8Array(4 * 64 ** 3);
  let seed = 1;
  for (let i = 0; i < data.length; i++) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    data[i] = seed >>> 24;
  }
  const texture = new Data3DTexture(data, 64, 64, 64);
  texture.minFilter = texture.magFilter = LinearFilter;
  texture.wrapS = texture.wrapT = texture.wrapR = RepeatWrapping;
  texture.unpackAlignment = 1;
  texture.needsUpdate = true;
  return texture;
}
let sculptMap: Data3DTexture | undefined;


/** One possible water streak per cell along a ledge: most are dry, and whole stretches are drier still. */
function streakTexture(): DataTexture {
  const data = new Uint8Array(STREAK_WIDTH * STREAK_HEIGHT * 4);
  let seed = 7;
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 2 ** 32;
  const smooth = MathUtils.smoothstep;
  // [channel, cell size m, longest run m, share of wet cells]
  for (const [channel, size, reach, share] of [[0, 0.3, 0.9, 0.34], [1, 1.1, 2.6, 0.34], [2, 0.55, 0.75, 0.13]] as const) {
    const count = Math.round(STREAK_PERIOD / size);
    const cell = STREAK_PERIOD / count;
    const stretch = Array.from({ length: count }, random); // drier and wetter stretches, a few cells long
    for (let k = 0; k < count; k++) {
      const at = k * 0.45;
      const low = Math.floor(at);
      const wet = MathUtils.lerp(stretch[low]!, stretch[(low + 1) % count]!, smooth(at - low, 0, 1));
      const dry = random() > share * smooth(wet, 0.3, 0.75) * 2;
      const a = random(), b = random(), centre = (k + random()) * cell, strength = 0.35 + 0.65 * random();
      if (dry) continue;
      const length = reach * (0.12 + 0.88 * b * b);
      for (let row = 0; row < STREAK_HEIGHT; row++) {
        const down = (row / STREAK_HEIGHT) * STREAK_REACH;
        if (down >= length) break;
        const width = cell * (0.06 + 0.42 * a * a) * (1 - 0.55 * (down / length));
        const soft = width * 0.6 + 0.01;
        const value = 255 * (1 - smooth(down, length * 0.35, length)) * strength;
        const texel = STREAK_PERIOD / STREAK_WIDTH;
        for (let x = Math.floor((centre - width - soft) / texel); x <= (centre + width + soft) / texel; x++) {
          const across = 1 - smooth(Math.abs((x + 0.5) * texel - centre), width - soft / 2, width + soft / 2);
          const i = (row * STREAK_WIDTH + ((x + STREAK_WIDTH) % STREAK_WIDTH)) * 4 + channel;
          data[i] = Math.max(data[i]!, Math.round(value * across));
        }
      }
    }
  }
  const texture = new DataTexture(data, STREAK_WIDTH, STREAK_HEIGHT);
  texture.wrapS = RepeatWrapping;
  texture.magFilter = LinearFilter;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  texture.needsUpdate = true;
  return texture;
}
let streakMap: DataTexture | undefined;

/** Carved lettering cut from a photo (credits.ts); representative, not a transcription. */
function writingTexture(): Texture {
  const texture = new TextureLoader().load(new URL('./assets/inscription.jpg', import.meta.url).href);
  texture.wrapS = RepeatWrapping;
  texture.anisotropy = QUALITY === 'light' ? 4 : 8;
  return texture;
}
let inscriptionMap: Texture | undefined;

function applySurface(material: MeshStandardMaterial, surface: Surface): void {
  const defines: Record<string, string> = {};
  const number = (value = 0) => value.toFixed(3);
  if (surface.blocks) defines.SURFACE_BLOCKS = `vec4(${surface.blocks.map(number).join(', ')})`;
  defines.SURFACE_TINT = number(surface.tint);
  defines.SURFACE_JOINT = number(surface.joint);
  defines.SURFACE_JOINT_WIDTH = number(surface.jointWidth);
  defines.SURFACE_EDGE = number(surface.edge);
  defines.SURFACE_DRIFT = number(surface.drift);
  defines.SURFACE_DRIFT_SIZE = number(surface.driftSize || 5);
  defines.SURFACE_PATCH = number(surface.patch);
  defines.SURFACE_STAIN = number(surface.stain);
  defines.SURFACE_DUST = number(surface.dust);
  defines.SURFACE_GLOSS = number(surface.gloss);
  if (surface.sculpt) defines.SURFACE_SCULPT = number(surface.sculpt);
  if (surface.pave) defines.SURFACE_PAVE = number(surface.pave);
  if (surface.meadow) defines.SURFACE_MEADOW = number(surface.meadow);
  if (surface.inscribe) defines.SURFACE_INSCRIBE = number(surface.inscribe);
  Object.assign((material.defines ??= {}), defines);

  material.onBeforeCompile = (shader) => {
    if (surface.inscribe) shader.uniforms.inscriptionMap = { value: (inscriptionMap ??= writingTexture()) };
    // lawn faces, tufts included, are lit like level ground
    if (surface.meadow) shader.fragmentShader = shader.fragmentShader.replace('#include <normal_fragment_maps>',
      '#include <normal_fragment_maps>\nnormal = normalize(mat3(viewMatrix) * vec3(0.0, 1.0, 0.0));');
    shader.uniforms.sculptMap = { value: (sculptMap ??= noiseTexture()) };
    shader.uniforms.streakMap = { value: (streakMap ??= streakTexture()) };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>
#ifndef USE_UV1
attribute vec2 uv1;
#endif
varying vec3 vSurfacePos;
varying vec3 vSurfaceNormal;
varying vec2 vMarks;`)
      .replace('#include <project_vertex>', `#include <project_vertex>
vSurfacePos = (modelMatrix * vec4(transformed, 1.0)).xyz;
vSurfaceNormal = mat3(modelMatrix) * objectNormal;
vMarks = uv1;`);
    const shifted = (chunk: string, map: string, uv: string) =>
      chunk.replace(`texture2D( ${map}, ${uv} )`, `textureGrad( ${map}, ${uv} + blockShift, dFdx( ${uv} ), dFdy( ${uv} ) )`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${NOISE}${GROUND}${STREAK}${surface.sculpt ? SCULPT : ''}`)
      .replace('#include <map_fragment>', `#include <map_fragment>\n${SHADE}`)
      .replace('#include <roughnessmap_fragment>', `${shifted(ShaderChunk.roughnessmap_fragment, 'roughnessMap', 'vRoughnessMapUv')}
roughnessFactor = clamp(roughnessFactor + surfaceRough, 0.05, 1.0);`)
      .replace('#include <normal_fragment_maps>', `${shifted(ShaderChunk.normal_fragment_maps, 'normalMap', 'vNormalMapUv')}
normal = normalize(normal - mat3(viewMatrix) * surfaceBump);`);
  };
  material.customProgramCacheKey = () => JSON.stringify(defines);
}

/** Sharpens textures seen at a slant and attaches the surface shader to materials that ask for it. */
function dressSurfaces(temple: Group, renderer: WebGLRenderer): void {
  const anisotropy = Math.min(QUALITY === 'light' ? 4 : 8, renderer.capabilities.getMaxAnisotropy());
  const done = new Set<MeshStandardMaterial>();
  temple.traverse((node) => {
    if (!(node instanceof Mesh)) return;
    for (const material of [node.material].flat()) {
      if (!(material instanceof MeshStandardMaterial) || done.has(material)) continue;
      done.add(material);
      for (const texture of [material.map, material.normalMap, material.roughnessMap]) {
        if (texture) texture.anisotropy = anisotropy;
      }
      const surface = material.userData.surface as Surface | undefined;
      // The marks in the second UV set drive the staining; without them the shader has nothing to go on.
      if (surface && node.geometry.attributes.uv1) applySurface(material, surface);
    }
  });
}

// ---- Trees and other shared meshes ----

/** Seconds, for the leaves' sway: advance it each frame; left alone, the trees stand still. */
export const treeWind = { value: 0 };

/** The cut-out leaf sheet (buildings/trees.py): soft edges, full crowns far off, round lighting, a light sway. */
function dressLeaves(material: MeshStandardMaterial): void {
  material.alphaToCoverage = true;
  material.onBeforeCompile = (shader) => {
    shader.uniforms.treeWind = treeWind;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float treeWind;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
{
  mat4 treeMatrix = modelMatrix;
  #ifdef USE_INSTANCING
  treeMatrix = modelMatrix * instanceMatrix;
  #endif
  vec3 treeAt = (treeMatrix * vec4(transformed, 1.0)).xyz;
  float give = smoothstep(2.0, 12.0, treeAt.y) * step(0.001, treeWind);
  float phase = treeMatrix[3].x * 0.37 + treeMatrix[3].z * 0.21;
  transformed.x += give * (0.09 * sin(treeWind * 0.9 + phase) + 0.02 * sin(treeWind * 3.1 + treeAt.x * 1.7 + treeAt.z * 1.3));
  transformed.y += give * 0.015 * sin(treeWind * 2.6 + treeAt.x * 2.1 + treeAt.z * 1.9);
}`);
    shader.fragmentShader = shader.fragmentShader
      // small mip levels average the leaves away: give some of their coverage back with distance
      .replace('#include <map_fragment>', `#include <map_fragment>
diffuseColor.a *= 1.0 + 0.2 * max(0.0, log2(max(length(dFdx(vMapUv)), length(dFdy(vMapUv))) * float(textureSize(map, 0).x)));`)
      // the normals describe the crown, not the card, so a card seen from behind must not flip them
      .replace('#include <normal_fragment_begin>', ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', ''));
  };
  material.customProgramCacheKey = () => 'leaves';
}

/** Draws every repeat of a mesh tagged `shared` in one call, and dresses the leaf material. */
function shareMeshes(temple: Group): void {
  temple.updateMatrixWorld(true);
  const groups = new Map<string, Mesh[]>();
  temple.traverse((node) => {
    if (!(node instanceof Mesh) || node instanceof InstancedMesh || !(node.userData.shared || node.parent?.userData.shared)) return;
    const key = `${node.geometry.uuid} ${[node.material].flat()[0]!.uuid}`;
    const group = groups.get(key);
    if (group) group.push(node);
    else groups.set(key, [node]);
  });
  const dressed = new Set<MeshStandardMaterial>();
  for (const meshes of groups.values()) {
    const first = meshes[0]!;
    const material = first.material as MeshStandardMaterial;
    if (!dressed.has(material)) {
      dressed.add(material);
      if (material.userData.cutout) dressLeaves(material);
      else if (material.userData.surface) {
        // the surface shader reads world positions, which must include each copy's own placement
        const compile = material.onBeforeCompile;
        material.onBeforeCompile = (shader, renderer) => {
          compile.call(material, shader, renderer);
          shader.vertexShader = shader.vertexShader.replace('vMarks = uv1;', `vMarks = uv1;
#ifdef USE_INSTANCING
vSurfacePos = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;
vSurfaceNormal = mat3(modelMatrix) * mat3(instanceMatrix) * objectNormal;
#endif`);
        };
      }
    }
    const all = new InstancedMesh(first.geometry, material, meshes.length);
    meshes.forEach((mesh, i) => {
      all.setMatrixAt(i, mesh.matrixWorld);
      mesh.removeFromParent();
    });
    all.userData = { ...(first.userData.part ? first.userData : first.parent?.userData ?? {}) };
    all.name = first.name;
    all.computeBoundingSphere();
    temple.add(all);
  }
}

export async function loadAll(renderer: WebGLRenderer, progress?: (done: number) => void): Promise<{ tour: Tour; temple: Group; collision: CollisionWorld }> {
  const ktx2 = new KTX2Loader().detectSupport(renderer);
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(ktx2);
  try {
    const [tour, temple, collisionScene] = await Promise.all([
      loadTour(),
      loadModel(loader, PATHS.temple, progress),
      loadModel(loader, PATHS.collision),
    ]);
    dressSurfaces(temple, renderer);
    shareMeshes(temple);
    return { tour, temple, collision: CollisionWorld.fromScene(collisionScene) };
  } finally {
    ktx2.dispose();
  }
}
