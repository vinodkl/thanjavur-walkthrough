import type { Group, WebGLRenderer } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { CollisionWorld } from './collision.ts';
import { validateTour, type Tour } from './tourData.ts';

// The only asset paths the viewer knows. Replacing these files is all it takes to change the temple.
const PATHS = { temple: 'models/temple.glb', collision: 'models/collision.glb', tour: 'data/tour.json' };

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

async function loadModel(loader: GLTFLoader, path: string): Promise<Group> {
  const data = await (await fetchFile(path)).arrayBuffer();
  if (data.byteLength < 12 || new DataView(data).getUint32(0, true) !== 0x46546c67) {
    throw new Error(`${path}: not a binary glTF (.glb) file`);
  }
  try {
    return (await loader.parseAsync(data, import.meta.env.BASE_URL + path.replace(/[^/]+$/, ''))).scene;
  } catch (error) {
    throw new Error(`${path}: could not be read (${(error as Error).message})`);
  }
}

export async function loadAll(renderer: WebGLRenderer): Promise<{ tour: Tour; temple: Group; collision: CollisionWorld }> {
  const ktx2 = new KTX2Loader().detectSupport(renderer);
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(ktx2);
  try {
    const [tour, temple, collisionScene] = await Promise.all([
      loadTour(),
      loadModel(loader, PATHS.temple),
      loadModel(loader, PATHS.collision),
    ]);
    return { tour, temple, collision: CollisionWorld.fromScene(collisionScene) };
  } finally {
    ktx2.dispose();
  }
}
