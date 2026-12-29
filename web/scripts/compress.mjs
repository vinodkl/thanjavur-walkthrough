// EXT_meshopt_compression for a .glb. Only vertex and index data are rewritten: names, extras, shared meshes,
// materials and images are carried over as they are.
import { readFileSync, renameSync, statSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';

// --decode IN OUT writes a plain copy of a compressed file (normals stay bytes), for tools that read the geometry.
const decode = process.argv[2] === '--decode';
if (decode) process.argv.splice(2, 1);
const input = process.argv[2] ?? fileURLToPath(new URL('../public/models/temple.glb', import.meta.url));
const output = process.argv[3] ?? input;
const EXT = 'EXT_meshopt_compression';

const file = readFileSync(input);
const jsonLength = file.readUInt32LE(12);
const json = JSON.parse(file.subarray(20, 20 + jsonLength).toString());
if (decode) {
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
if (json.extensionsUsed?.includes(EXT)) {
  console.log(`${input}: already compressed`);
  process.exit(0);
}
const bin = file.subarray(28 + jsonLength);
await MeshoptEncoder.ready;

const SIZE = { 5121: 1, 5123: 2, 5125: 4, 5126: 4 };
const COUNT = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const ARRAY = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };

/** The accessor's values, tightly packed in a fresh array. */
function read(index) {
  const a = originals[index];
  if (a.sparse) throw new Error('sparse accessors are not handled');
  const view = json.bufferViews[a.bufferView];
  const element = SIZE[a.componentType] * COUNT[a.type];
  const stride = view.byteStride ?? element;
  const start = (view.byteOffset ?? 0) + (a.byteOffset ?? 0);
  const bytes = new Uint8Array(a.count * element);
  for (let i = 0; i < a.count; i++) bytes.set(bin.subarray(start + i * stride, start + i * stride + element), i * element);
  return new ARRAY[a.componentType](bytes.buffer);
}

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
function packed(data, count, stride, mode, filter, target) {
  const encoded = MeshoptEncoder.encodeGltfBuffer(data, count, stride, mode);
  views.push({
    buffer: 1, byteOffset: rawOffset, byteLength: count * stride, target,
    ...(mode === 'ATTRIBUTES' ? { byteStride: stride } : {}),
    extensions: { [EXT]: { buffer: 0, byteOffset: append(encoded), byteLength: encoded.length, byteStride: stride, count, mode, filter } },
  });
  rawOffset += Math.ceil((count * stride) / 4) * 4;
  return views.length - 1;
}

// Primitives that share an index or vertex accessor are reordered together, once.
const groups = new Map();
for (const mesh of json.meshes) {
  for (const p of mesh.primitives) {
    if (p.indices === undefined || (p.mode ?? 4) !== 4 || p.targets) throw new Error(`${mesh.name}: not plain indexed triangles`);
    const key = `${p.indices}:${JSON.stringify(p.attributes)}`;
    p.key = key;
    if (!groups.has(key)) groups.set(key, { indices: p.indices, attributes: { ...p.attributes } });
  }
}
// Each group gets accessors of its own, since two groups that share one need not end up in the same vertex order.
const originals = json.accessors;
json.accessors = [];
const fresh = (index) => json.accessors.push({ ...originals[index] }) - 1;

for (const p of groups.values()) {
  const indices = Uint32Array.from(read(p.indices));
  const [remap, unique] = MeshoptEncoder.reorderMesh(indices, true, true);
  for (const [name, index] of Object.entries(p.attributes)) {
    const at = fresh(index);
    p.attributes[name] = at;
    const a = json.accessors[at];
    if (a.componentType !== 5126) throw new Error(`${name}: expected floats`);
    const n = COUNT[a.type];
    const source = read(index); // the original numbering
    const data = new Float32Array(unique * n);
    for (let v = 0; v < remap.length; v++) if (remap[v] !== 0xffffffff) data.set(source.subarray(v * n, v * n + n), remap[v] * n);
    a.count = unique;
    delete a.byteOffset;
    if (name === 'NORMAL') {
      const four = new Float32Array(unique * 4);
      for (let v = 0; v < unique; v++) four.set(data.subarray(v * 3, v * 3 + 3), v * 4);
      a.componentType = 5120; // normalised bytes (KHR_mesh_quantization)
      a.normalized = true;
      delete a.min;
      delete a.max;
      a.bufferView = packed(MeshoptEncoder.encodeFilterOct(four, unique, 4, 8), unique, 4, 'ATTRIBUTES', 'OCTAHEDRAL', 34962);
    } else {
      // Floats on a fixed binary grid, stored as the filter's (exponent, 24-bit integer): positions to 1/512 m
      // (under 1 mm of error), texture places to half a texel of a 1024 tile, the stain marks to 1/256 m.
      const power = name === 'TEXCOORD_1' ? 8 : name === 'POSITION' ? 9 : 11;
      const words = new Int32Array(unique * n);
      for (let i = 0; i < words.length; i++) {
        const value = Math.round(data[i] * 2 ** power);
        if (Math.abs(value) >= 2 ** 23) throw new Error(`${name}: ${data[i]} is out of range`);
        words[i] = ((-power & 0xff) << 24) | (value & 0xffffff);
      }
      if (name === 'POSITION') {
        a.min = a.min.map((x) => Math.round(x * 2 ** power) / 2 ** power);
        a.max = a.max.map((x) => Math.round(x * 2 ** power) / 2 ** power);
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

for (const image of json.images ?? []) {
  const view = json.bufferViews[image.bufferView];
  const bytes = bin.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength);
  views.push({ buffer: 0, byteOffset: append(bytes), byteLength: view.byteLength });
  image.bufferView = views.length - 1;
}
if (json.animations || json.skins) throw new Error('animations and skins are not handled');

json.bufferViews = views;
json.buffers = [{ byteLength: offset }, { byteLength: rawOffset, extensions: { [EXT]: { fallback: true } } }];
for (const key of ['extensionsUsed', 'extensionsRequired']) json[key] = [...new Set([...(json[key] ?? []), EXT, 'KHR_mesh_quantization'])];

write(output, chunks, offset);
console.log(`${output}: ${(file.length / 1e6).toFixed(1)} MB -> ${(statSync(output).size / 1e6).toFixed(1)} MB`);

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
  writeFileSync(`${output}.tmp`, Buffer.concat([header, text, binHeader, ...parts]));
  renameSync(`${output}.tmp`, output);
}
