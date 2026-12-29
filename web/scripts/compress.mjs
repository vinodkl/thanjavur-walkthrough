// EXT_meshopt_compression for a .glb. Default mode rewrites only vertex and index data: names, extras, shared meshes,
// materials and images are carried over as they are.
// --decode IN OUT writes a plain copy of a compressed file (normals stay bytes), for tools that read the geometry.
// --light [IN] [OUT] builds a mobile-friendly variant (default: temple.glb -> temple-light.glb) with smaller textures,
// simplified far/ornate geometry, and fewer distant background trees.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';

const defaultFull = fileURLToPath(new URL('../public/models/temple.glb', import.meta.url));
const defaultLight = fileURLToPath(new URL('../public/models/temple-light.glb', import.meta.url));

const mode = process.argv[2] === '--decode' ? 'decode' : process.argv[2] === '--light' ? 'light' : 'compress';
if (mode !== 'compress') process.argv.splice(2, 1);
const input = process.argv[2] ?? defaultFull;
const output = process.argv[3] ?? (mode === 'light' ? defaultLight : input);
if (mode === 'light' && resolve(output) === resolve(defaultFull)) {
  throw new Error('Refusing to overwrite temple.glb in --light mode');
}
const EXT = 'EXT_meshopt_compression';

const file = readFileSync(input);
const jsonLength = file.readUInt32LE(12);
const json = JSON.parse(file.subarray(20, 20 + jsonLength).toString());

if (mode === 'decode') {
  await MeshoptDecoder.ready;
  const source = file.subarray(28 + jsonLength);
  const parts = [];
  let size = 0;
  for (const view of json.bufferViews) {
    const packed = view.extensions?.[EXT];
    let bytes = source.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength);
    if (packed) {
      bytes = new Uint8Array(packed.count * packed.byteStride);
      const from = source.subarray(packed.byteOffset, packed.byteOffset + packed.byteLength);
      MeshoptDecoder.decodeGltfBuffer(bytes, packed.count, packed.byteStride, from, packed.mode, packed.filter);
      delete view.extensions;
    }
    const padded = new Uint8Array(Math.ceil(bytes.length / 4) * 4);
    padded.set(bytes);
    Object.assign(view, { buffer: 0, byteOffset: size, byteLength: bytes.length });
    parts.push(padded);
    size += padded.length;
  }
  json.buffers = [{ byteLength: size }];
  for (const key of ['extensionsUsed', 'extensionsRequired']) json[key] = json[key].filter((name) => name !== EXT);
  write(output, parts, size);
  process.exit(0);
}

const isLight = mode === 'light';
if (!isLight && json.extensionsUsed?.includes(EXT)) {
  console.log(`${input}: already compressed`);
  process.exit(0);
}

const rawBin = file.subarray(28 + jsonLength);
await MeshoptEncoder.ready;
if (isLight) {
  await MeshoptDecoder.ready;
  await MeshoptSimplifier.ready;
}

// Decode any already-meshopt-compressed bufferViews in memory so --light works on both raw and compressed inputs.
const decodedViews = json.bufferViews.map((view) => {
  const packed = view.extensions?.[EXT];
  if (packed) {
    const out = new Uint8Array(packed.count * packed.byteStride);
    const from = rawBin.subarray(packed.byteOffset, packed.byteOffset + packed.byteLength);
    MeshoptDecoder.decodeGltfBuffer(out, packed.count, packed.byteStride, from, packed.mode, packed.filter);
    return out;
  }
  return rawBin.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength);
});

const SIZE = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
const COUNT = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const ARRAY = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };

/** The accessor's values, tightly packed in a fresh typed array. */
function read(index) {
  const a = originals[index];
  if (a.sparse) throw new Error('sparse accessors are not handled');
  const view = json.bufferViews[a.bufferView];
  const raw = decodedViews[a.bufferView];
  const element = SIZE[a.componentType] * COUNT[a.type];
  const stride = view.byteStride ?? element;
  const start = a.byteOffset ?? 0;
  const bytes = new Uint8Array(a.count * element);
  for (let i = 0; i < a.count; i++) bytes.set(raw.subarray(start + i * stride, start + i * stride + element), i * element);
  return new ARRAY[a.componentType](bytes.buffer);
}

/** Reads an attribute accessor as Float32Array (converting normalized Int8 normals back to [-1, 1]). */
function readFloat(index) {
  const a = originals[index];
  const values = read(index);
  if (a.componentType === 5126) return values;
  if (a.componentType === 5120 && a.normalized) {
    const out = new Float32Array(values.length);
    for (let i = 0; i < values.length; i++) out[i] = Math.max(-1, values[i] / 127);
    return out;
  }
  throw new Error(`accessor ${index}: unsupported componentType ${a.componentType}`);
}

/** Deterministic background-tree thinning for --light: keeps all courtyard, approach and gate trees. */
function pruneBackgroundTrees() {
  const strideByPrefix = [
    ['tree-horizon-', 5],
    ['tree-sivaganga-park-', 3],
    ['tree-ditch-', 3],
    ['tree-moat-w-', 3],
    ['tree-canal-bush-', 3],
    ['tree-statue-park-', 3],
    ['tree-strip-south-scrub-', 3],
    ['tree-hedge-', 2],
    ['tree-west-yard-', 2],
    ['tree-south-palm-back-', 2],
    ['tree-south-palm-', 2],
    ['tree-canal-bank-trees-', 2],
  ];
  const seen = new Map();
  const keep = new Array(json.nodes.length).fill(true);
  let removed = 0;
  for (let i = 0; i < json.nodes.length; i++) {
    const name = json.nodes[i].name ?? '';
    const match = strideByPrefix.find(([prefix]) => name.startsWith(prefix));
    if (!match) continue;
    const [prefix, stride] = match;
    const n = seen.get(prefix) ?? 0;
    seen.set(prefix, n + 1);
    if (n % stride !== 0) {
      keep[i] = false;
      removed++;
    }
  }
  if (removed === 0) return;
  const remap = new Int32Array(json.nodes.length).fill(-1);
  const nextNodes = [];
  for (let i = 0; i < json.nodes.length; i++) {
    if (!keep[i]) continue;
    remap[i] = nextNodes.length;
    nextNodes.push(json.nodes[i]);
  }
  for (const node of nextNodes) {
    if (node.children) node.children = node.children.map((c) => remap[c]).filter((c) => c >= 0);
  }
  for (const scene of json.scenes ?? []) {
    if (scene.nodes) scene.nodes = scene.nodes.map((c) => remap[c]).filter((c) => c >= 0);
  }
  json.nodes = nextNodes;
  console.log(`light: thinned ${removed} distant background tree nodes (${nextNodes.length} nodes kept)`);
}

/** Simplification policy per mesh & material for --light.
 * Protects everything within ~15 m of walking routes and tour stops (entrance/fort, sanctum, Nandi pavilion,
 * hall interiors & pillars, cloister, guardians, passage figures, shrine doorways, murals, lamps, grilles).
 * Simplifies mainly high tower tiers, upper gopuram/shrine roofs (height-locked above doorway level), and dense tufts. */
function simplifyPolicy(meshName, matName) {
  // 100% untouched: entrance/fort, sanctum, Nandi pavilion, hall & porch interiors/pillars/lamps, cloister,
  // close figures/guardians/small shrines, murals, ceilings, floors, grounds, trees, grilles, doors.
  if (
    /mural|ceiling|tree|ground|path|floor|slab|water|sign|plaque|lingam|sanctum|nandi-mandapa|mahamandapa-interior|mahamandapa-pillars|mahamandapa-aisle-pillar|mahamandapa-lamps|ardhamandapa-interior|ardhamandapa-pillars|ardhamandapa-lamps|porch-|maratha-entrance|fort-wall|moat-walls|forecourt-walls|gate-fences|keralantakan-fort-join|rajarajan-dvarapalas|rajarajan-small-shrines|lower-passage-figures|cloister-|varahi-shrine|karuvurar-shrine|court-fixtures|flagpole|vimana-opening-bars/.test(
      meshName,
    ) ||
    /mural|ceiling|floor|joint|linga-stone|gate-wood|gilded|lamp|cloth|painted|whitewash/.test(matName)
  ) {
    return null;
  }
  // High tower tiers (14-60 m up in the air): never seen close up
  if (/vimana-tower-shrines|vimana-crown|vimana-capstone-nandis|vimana-niches-upper|vimana-tower$/.test(meshName)) {
    return { ratio: 0.14, error: 0.22, flags: ['ErrorAbsolute', 'Prune', 'Permissive'] };
  }
  // Gopurams: keep lower granite portal, doors and iron grilles untouched; simplify upper stucco/stone above 6.5-7 m
  if (/gopuram/.test(meshName)) {
    if (/stucco/.test(matName)) {
      return { ratio: 0.18, error: 0.12, flags: ['ErrorAbsolute', 'Prune', 'Permissive'], lockBelowY: 6.5 };
    }
    if (/gate-stone/.test(matName)) {
      return { ratio: 0.45, error: 0.03, flags: ['ErrorAbsolute'], lockBelowY: 7.0 };
    }
    return null;
  }
  // Multi-tiered courtyard shrines: lock doorway, porch capitals & roof parapet (< 7.2 m), simplify upper tower only
  if (/subrahmanya|amman|ganesha|chandikeshvara|dakshinamurti|nataraja-mandapa/.test(meshName)) {
    if (/granite-dark|granite-base/.test(matName)) return null;
    return { ratio: 0.20, error: 0.09, flags: ['ErrorAbsolute', 'Permissive'], lockBelowY: 7.2 };
  }
  // Exterior vimana walls & lower niches (5-20 m): lock lower base (< 7 m), never prune
  if (/vimana-walls/.test(meshName)) {
    return { ratio: 0.22, error: 0.08, flags: ['ErrorAbsolute', 'Permissive'], lockBelowY: 7.0 };
  }
  if (/vimana-niches-lower/.test(meshName)) {
    return { ratio: 0.24, error: 0.05, flags: ['ErrorAbsolute', 'Permissive'] };
  }
  // Distant outer enclosure wall (cloister interiors are separate untouched cloister-* meshes)
  if (/enclosure-wall/.test(meshName)) {
    return { ratio: 0.35, error: 0.08, flags: ['ErrorAbsolute', 'Permissive'] };
  }
  // Dense lawn grass tufts
  if (/lawn-kerbs/.test(meshName)) {
    return { ratio: 0.28, error: 0.05, flags: ['ErrorAbsolute', 'Prune'] };
  }
  // Dance gallery reliefs: strict 18 mm error, no Prune, no Permissive so faces and straight frames stay crisp
  if (/karana-panels/.test(meshName)) {
    return { ratio: 0.42, error: 0.018, flags: ['ErrorAbsolute'] };
  }
  // Smooth monolithic Nandi statue: strict 12 mm error, no Prune, no Permissive
  if (/^nandi$/.test(meshName)) {
    return { ratio: 0.35, error: 0.012, flags: ['ErrorAbsolute'] };
  }
  // Remaining exterior masonry walls (main-base, mahamandapa-walls, ardhamandapa-walls, enclosure-wall):
  // strict error without Prune or Permissive so straight edges stay straight.
  return { ratio: 0.45, error: 0.03, flags: ['ErrorAbsolute'] };
}

/** Resizes and re-encodes WebP images for --light using Python Pillow (keeps murals detailed, shrinks tiles/ARM/atlas). */
function resizeImagesForLight() {
  const images = json.images ?? [];
  if (images.length === 0) return [];
  const dir = mkdtempSync(join(tmpdir(), 'temple-light-img-'));
  try {
    const manifest = images.map((img, i) => {
      const view = json.bufferViews[img.bufferView];
      const bytes = decodedViews[img.bufferView].subarray(0, view.byteLength);
      const src = join(dir, `in_${i}.webp`);
      const dst = join(dir, `out_${i}.webp`);
      writeFileSync(src, bytes);
      const name = img.name ?? '';
      let maxDim = 512;
      let quality = 74;
      let normalize = false;
      if (/^mural-wall-/.test(name)) {
        maxDim = 2048;
        quality = 74;
      } else if (/^mural-/.test(name)) {
        maxDim = 1024;
        quality = 74;
      } else if (name === 'ceiling' || name === 'tree-atlas') {
        maxDim = 1024;
        quality = 72;
      } else if (/-arm$/.test(name)) {
        maxDim = 256;
        quality = 78;
      } else if (/-normal$/.test(name)) {
        maxDim = 512;
        quality = 78;
        normalize = true;
      }
      return { name, src, dst, maxDim, quality, normalize };
    });
    writeFileSync(join(dir, 'manifest.json'), JSON.stringify(manifest));
    const py = `
import json, math, sys
from PIL import Image

with open(sys.argv[1]) as f:
    items = json.load(f)

for item in items:
    im = Image.open(item['src'])
    w, h = im.size
    m = item['maxDim']
    if max(w, h) > m:
        scale = m / max(w, h)
        nw = max(4, int(round(w * scale)))
        nh = max(4, int(round(h * scale)))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if item['normalize']:
        im = im.convert('RGB')
        px = bytearray(im.tobytes())
        for i in range(0, len(px), 3):
            nx = px[i] / 127.5 - 1.0
            ny = px[i + 1] / 127.5 - 1.0
            nz = px[i + 2] / 127.5 - 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln > 1e-5:
                inv = 127.5 / ln
                px[i] = max(0, min(255, int(round(nx * inv + 127.5))))
                px[i + 1] = max(0, min(255, int(round(ny * inv + 127.5))))
                px[i + 2] = max(0, min(255, int(round(nz * inv + 127.5))))
        im = Image.frombytes('RGB', im.size, bytes(px))
    im.save(item['dst'], 'WEBP', quality=item['quality'], method=6)
`;
    execFileSync('python3', ['-c', py, join(dir, 'manifest.json')], { stdio: 'inherit' });
    return manifest.map((item) => readFileSync(item.dst));
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

if (isLight) pruneBackgroundTrees();

const chunks = [];
let offset = 0;
let rawOffset = 0;
const views = [];
const append = (bytes) => {
  const at = offset;
  const padded = new Uint8Array(Math.ceil(bytes.length / 4) * 4);
  padded.set(bytes);
  chunks.push(padded);
  offset += padded.length;
  return at;
};
function packed(data, count, stride, modeName, filter, target) {
  const encoded = MeshoptEncoder.encodeGltfBuffer(data, count, stride, modeName);
  views.push({
    buffer: 1,
    byteOffset: rawOffset,
    byteLength: count * stride,
    target,
    ...(modeName === 'ATTRIBUTES' ? { byteStride: stride } : {}),
    extensions: { [EXT]: { buffer: 0, byteOffset: append(encoded), byteLength: encoded.length, byteStride: stride, count, mode: modeName, filter } },
  });
  rawOffset += Math.ceil((count * stride) / 4) * 4;
  return views.length - 1;
}

// Primitives that share an index or vertex accessor are reordered (and in --light, simplified) together, once.
const groups = new Map();
for (const mesh of json.meshes) {
  for (const p of mesh.primitives) {
    if (p.indices === undefined || (p.mode ?? 4) !== 4 || p.targets) throw new Error(`${mesh.name}: not plain indexed triangles`);
    const mat = json.materials?.[p.material];
    const hasTex = !!(
      mat?.pbrMetallicRoughness?.baseColorTexture ||
      mat?.pbrMetallicRoughness?.metallicRoughnessTexture ||
      mat?.normalTexture ||
      mat?.occlusionTexture ||
      mat?.emissiveTexture
    );
    const hasSurface = !!mat?.extras?.surface;
    const matName = mat?.name ?? '';
    const isMural = /^mural|^tree$/.test(matName);
    const attrs = { ...p.attributes };
    if (isLight) {
      if (!hasTex) delete attrs.TEXCOORD_0;
      if (!hasSurface) delete attrs.TEXCOORD_1;
    }
    const key = isLight ? `${mesh.name}:${matName}:${p.indices}:${JSON.stringify(attrs)}` : `${p.indices}:${JSON.stringify(attrs)}`;
    p.key = key;
    if (!groups.has(key)) groups.set(key, { meshName: mesh.name, matName, isMural, indices: p.indices, attributes: attrs });
  }
}
// Each group gets accessors of its own, since two groups that share one need not end up in the same vertex order.
const originals = json.accessors;
json.accessors = [];
const fresh = (index) => json.accessors.push({ ...originals[index] }) - 1;

let totalOrigTris = 0;
let totalNewTris = 0;

for (const p of groups.values()) {
  let indices = Uint32Array.from(read(p.indices));
  const origTris = indices.length / 3;
  totalOrigTris += origTris;

  if (isLight && origTris > 300) {
    const policy = simplifyPolicy(p.meshName, p.matName);
    if (policy) {
      const positions = readFloat(p.attributes.POSITION);
      const target = Math.max(12, Math.floor(origTris * policy.ratio) * 3);
      let simplified;
      if (policy.lockBelowY !== undefined) {
        const vCount = positions.length / 3;
        const lock = new Uint8Array(vCount);
        for (let v = 0; v < vCount; v++) {
          if (positions[v * 3 + 1] < policy.lockBelowY) lock[v] = 1;
        }
        const dummy = new Float32Array(vCount);
        [simplified] = MeshoptSimplifier.simplifyWithAttributes(
          indices,
          positions,
          3,
          dummy,
          1,
          [0],
          lock,
          target,
          policy.error,
          policy.flags,
        );
      } else {
        [simplified] = MeshoptSimplifier.simplify(indices, positions, 3, target, policy.error, policy.flags);
      }
      if (simplified.length >= 12) indices = simplified;
    }
  }
  totalNewTris += indices.length / 3;

  const [remap, unique] = MeshoptEncoder.reorderMesh(indices, true, true);
  for (const [name, index] of Object.entries(p.attributes)) {
    const at = fresh(index);
    p.attributes[name] = at;
    const a = json.accessors[at];
    const n = COUNT[a.type];
    const source = readFloat(index); // the original numbering
    const data = new Float32Array(unique * n);
    for (let v = 0; v < remap.length; v++) {
      if (remap[v] !== 0xffffffff) data.set(source.subarray(v * n, v * n + n), remap[v] * n);
    }
    a.count = unique;
    delete a.byteOffset;
    if (name === 'NORMAL') {
      const four = new Float32Array(unique * 4);
      for (let v = 0; v < unique; v++) four.set(data.subarray(v * 3, v * 3 + 3), v * 4);
      a.componentType = 5120; // normalised bytes (KHR_mesh_quantization)
      a.normalized = true;
      delete a.min;
      delete a.max;
      a.bufferView = packed(MeshoptEncoder.encodeFilterOct(four, unique, 4, isLight ? 6 : 8), unique, 4, 'ATTRIBUTES', 'OCTAHEDRAL', 34962);
    } else {
      a.componentType = 5126;
      delete a.normalized;
      // Floats on a fixed binary grid, stored as the filter's (exponent, 24-bit integer):
      // full: positions 1/512 m, texture places 1/2048, stain marks 1/256 m.
      // light: positions 1/256 m (~4 mm), repeating tile UVs 1/128 (1/2048 on murals/trees), stain marks 1/128 m.
      const power = isLight
        ? name === 'TEXCOORD_1'
          ? 7
          : name === 'POSITION'
            ? 8
            : p.isMural
              ? 11
              : 7
        : name === 'TEXCOORD_1'
          ? 8
          : name === 'POSITION'
            ? 9
            : 11;
      const words = new Int32Array(unique * n);
      const min = name === 'POSITION' ? [Infinity, Infinity, Infinity] : null;
      const max = name === 'POSITION' ? [-Infinity, -Infinity, -Infinity] : null;
      const scale = 2 ** power;
      for (let i = 0; i < words.length; i++) {
        const value = Math.round(data[i] * scale);
        if (Math.abs(value) >= 2 ** 23) throw new Error(`${name}: ${data[i]} is out of range`);
        words[i] = ((-power & 0xff) << 24) | (value & 0xffffff);
        if (min) {
          const q = value / scale;
          const c = i % 3;
          if (q < min[c]) min[c] = q;
          if (q > max[c]) max[c] = q;
        }
      }
      if (min) {
        a.min = min;
        a.max = max;
      }
      a.bufferView = packed(new Uint8Array(words.buffer), unique, n * 4, 'ATTRIBUTES', 'EXPONENTIAL', 34962);
    }
  }
  const at = fresh(p.indices);
  p.indices = at;
  const a = json.accessors[at];
  const short = unique < 65535;
  a.componentType = short ? 5123 : 5125;
  a.count = indices.length;
  delete a.byteOffset;
  delete a.min;
  delete a.max;
  const data = short ? Uint16Array.from(indices) : indices;
  a.bufferView = packed(new Uint8Array(data.buffer), indices.length, short ? 2 : 4, 'TRIANGLES', 'NONE', 34963);
}

for (const mesh of json.meshes) {
  for (const p of mesh.primitives) Object.assign(p, ((q) => ({ indices: q.indices, attributes: q.attributes }))(groups.get(p.key)));
  for (const p of mesh.primitives) delete p.key;
}

const lightImages = isLight ? resizeImagesForLight() : null;
for (let i = 0; i < (json.images ?? []).length; i++) {
  const image = json.images[i];
  const view = json.bufferViews[image.bufferView];
  const bytes = lightImages ? lightImages[i] : decodedViews[image.bufferView].subarray(0, view.byteLength);
  views.push({ buffer: 0, byteOffset: append(bytes), byteLength: bytes.length });
  image.bufferView = views.length - 1;
}
if (json.animations || json.skins) throw new Error('animations and skins are not handled');

json.bufferViews = views;
json.buffers = [{ byteLength: offset }, { byteLength: rawOffset, extensions: { [EXT]: { fallback: true } } }];
for (const key of ['extensionsUsed', 'extensionsRequired']) {
  json[key] = [...new Set([...(json[key] ?? []), EXT, 'KHR_mesh_quantization'])];
}

write(output, chunks, offset);
console.log(
  `${output}: ${(file.length / 1e6).toFixed(2)} MB -> ${(statSync(output).size / 1e6).toFixed(2)} MB` +
    (isLight ? ` (unique tris: ${totalOrigTris} -> ${totalNewTris})` : ''),
);

function write(path, parts, size) {
  let text = Buffer.from(JSON.stringify(json));
  text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, ' ')]);
  const header = Buffer.alloc(20);
  header.writeUInt32LE(0x46546c67, 0);
  header.writeUInt32LE(2, 4);
  header.writeUInt32LE(28 + text.length + size, 8);
  header.writeUInt32LE(text.length, 12);
  header.writeUInt32LE(0x4e4f534a, 16);
  const binHeader = Buffer.alloc(8);
  binHeader.writeUInt32LE(size, 0);
  binHeader.writeUInt32LE(0x004e4942, 4);
  writeFileSync(`${path}.tmp`, Buffer.concat([header, text, binHeader, ...parts]));
  renameSync(`${path}.tmp`, path);
}
