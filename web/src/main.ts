import './style.css';
import { InstancedMesh, Material, Mesh, MeshBasicMaterial, Object3D, PerspectiveCamera, Raycaster, RingGeometry, Scene, Timer, Vector2, Vector3 } from 'three';
import { RADIUS } from './collision.ts';
import { blenderToThree } from './coords.ts';
import { createCredits } from './credits.ts';
import { installDevHooks } from './dev.ts';
import { createPathfinder } from './guide.ts';
import { createHint } from './hint.ts';
import { createSound, type FloorSurface } from './sound.ts';
import { createEnvironment, createRenderer } from './environment.ts';
import { bindInput } from './input.ts';
import { loadAll, treeWind } from './loaders.ts';
import { createMarkers } from './markers.ts';
import { createMinimap } from './minimap.ts';
import { createPanel } from './panel.ts';
import { bindSettings, loadSettings } from './settings.ts';
import type { Stop } from './tourData.ts';
import { FOV, Walker, type Pose } from './walker.ts';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

function classifyMaterial(material: Material | undefined): FloorSurface | null {
  if (!material) return null;
  const surface = material.userData?.surface as { meadow?: number; pave?: number } | undefined;
  if (surface?.meadow) return 'grass';
  if (surface?.pave === 1) return 'brick';
  if (surface?.pave && surface.pave >= 2) return 'stone';
  const name = material.name.toLowerCase();
  if (/lawn|grass|earth|sand/.test(name)) return 'grass';
  if (/brick/.test(name)) return 'brick';
  if (/granite|hall-floor|fort-stone|path/.test(name)) return 'stone';
  return null;
}

/** Fast per-footstep floor detector: raycasts down only against low-poly ground/platform meshes. */
function createFloorDetector(temple: Object3D) {
  const floors: Mesh[] = [];
  temple.traverse((node) => {
    if (!(node instanceof Mesh) || node instanceof InstancedMesh) return;
    const tris = (node.geometry.index ? node.geometry.index.count : node.geometry.attributes.position?.count ?? 0) / 3;
    if (tris > 12000) return;
    const mats = [node.material].flat();
    if (mats.some((m) => classifyMaterial(m) !== null)) floors.push(node);
  });
  const down = new Vector3(0, -1, 0);
  const origin = new Vector3();
  const ray = new Raycaster();
  ray.near = 0;
  ray.far = 0.75;
  return (feet: Vector3, indoor: number): FloorSurface => {
    if (indoor > 0.35 || floors.length === 0) return 'stone';
    origin.set(feet.x, feet.y + 0.35, feet.z);
    ray.set(origin, down);
    const hits = ray.intersectObjects(floors, false);
    for (const hit of hits) {
      const mesh = hit.object as Mesh;
      const mats = [mesh.material].flat();
      const mat = hit.face ? mats[hit.face.materialIndex] ?? mats[0] : mats[0];
      const kind = classifyMaterial(mat);
      if (kind) return kind;
    }
    return 'stone';
  };
}

function showError(error: unknown): void {
  console.error(error);
  $('start').hidden = true;
  $('hud').hidden = true;
  $('error').hidden = false;
  $('error-message').textContent = error instanceof Error ? error.message : String(error);
}

async function main(): Promise<void> {
  const canvas = $<HTMLCanvasElement>('view');
  const settings = loadSettings();
  const { stepSpeed } = bindSettings(settings);

  const renderer = createRenderer(canvas);
  const scene = new Scene();
  const camera = new PerspectiveCamera(FOV.default, 1, 0.08, 6000);
  const resize = () => {
    renderer.setSize(innerWidth, innerHeight, false);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
  };
  addEventListener('resize', resize);
  resize();

  const { tour, temple, collision } = await loadAll(renderer, (done) => {
    $<HTMLProgressElement>('load').value = done;
    $('begin').textContent = `Loading ${Math.round(done * 100)}%`;
  });
  scene.add(temple);
  const environment = createEnvironment(scene, temple, renderer);
  const walker = new Walker(collision, camera, settings);
  const findPath = createPathfinder(collision);
  const sound = createSound($<HTMLButtonElement>('sound-toggle'), $<HTMLInputElement>('set-volume'));
  const detectFloor = createFloorDetector(temple);
  const hint = createHint();

  const pose = (place: { position: Stop['position']; lookAt: Stop['lookAt'] }): Pose => ({
    feet: new Vector3(...blenderToThree(place.position)),
    lookAt: new Vector3(...blenderToThree(place.lookAt)),
  });
  walker.jumpTo(pose(tour.spawn));

  let started = false;
  let current = -1; // index into tour.stops; -1 is the spawn point

  let fading = 0;
  const fadeJump = (to: Pose) => {
    walker.halt();
    if (settings.reducedMotion) return walker.jumpTo(to);
    const fade = $('fade');
    fade.classList.add('on');
    clearTimeout(fading);
    fading = window.setTimeout(() => {
      walker.jumpTo(to);
      fade.classList.remove('on');
    }, 260);
  };
  const setStop = (index: number) => {
    current = index;
    $('stop-title').textContent = tour.stops[index]!.title;
    $<HTMLButtonElement>('prev').disabled = index <= 0;
    $<HTMLButtonElement>('next').disabled = index >= tour.stops.length - 1;
  };
  const goToStop = (index: number, smooth: boolean) => {
    const stop = tour.stops[index];
    if (!stop) return;
    clearTimeout(fading);
    $('fade').classList.remove('on');
    setStop(index);
    const to = pose(stop);
    dwell = 0;
    const path = smooth && !settings.reducedMotion ? findPath(walker.body.feet, to.feet) : null;
    if (!path) {
      fadeJump(to);
      if (playing) dwell = DWELL;
      return;
    }
    walker.followPath(
      path,
      to,
      () => {
        if (playing) dwell = DWELL;
      },
      () => {
        fadeJump(to);
        if (playing) dwell = DWELL;
      },
    );
  };

  // The guided tour: walk to a stop, linger, walk on.
  const DWELL = 9; // seconds at each stop
  let playing = false;
  let dwell = 0;
  let resume = false; // paused on the way to the current stop
  const showPlay = () => {
    const button = $<HTMLButtonElement>('play');
    button.textContent = playing ? 'Pause \u275a\u275a' : current >= 0 ? 'Resume \u25b6\ufe0e' : 'Tour \u25b6\ufe0e';
    button.setAttribute('aria-label', playing ? 'Pause the guided tour' : 'Start the guided tour');
  };
  const pause = () => {
    if (!playing) return;
    playing = false;
    resume = walker.following || resume;
    walker.stopFollowing();
    dwell = 0;
    showPlay();
  };
  const play = () => {
    playing = true;
    const last = current === tour.stops.length - 1;
    if (resume && current >= 0) goToStop(current, true);
    else goToStop(last ? 0 : current + 1, true);
    resume = false;
    showPlay();
  };
  $('play').addEventListener('click', () => {
    hint.dismiss();
    if (playing) pause();
    else play();
  });
  const runTour = (dt: number) => {
    if (!playing) return;
    if (walker.keys.size > 0) return pause();
    if (dwell <= 0) return;
    dwell -= dt;
    if (dwell > 0) return;
    if (current < tour.stops.length - 1) goToStop(current + 1, true);
    else pause();
  };
  /** Arrives at a stop at once, with no fade (used by the dev hooks). */
  const cutToStop = (index: number) => {
    clearTimeout(fading);
    $('fade').classList.remove('on');
    setStop(index);
    walker.jumpTo(pose(tour.stops[index]!));
  };
  $<HTMLButtonElement>('prev').disabled = true;
  $('prev').addEventListener('click', () => {
    hint.dismiss();
    goToStop(current - 1, true);
  });
  $('next').addEventListener('click', () => {
    hint.dismiss();
    goToStop(current + 1, true);
  });

  const panel = createPanel();
  const markers = createMarkers($('markers'), tour.highlights, (highlight, from) => {
    credits.hide();
    panel.show(highlight, from);
  });
  const minimap = createMinimap($('map'), tour, (i) => {
    hint.dismiss();
    pause();
    resume = false;
    goToStop(i, false);
    showPlay();
  });

  const settingsForm = $('settings');
  const settingsToggle = $('settings-toggle');
  const showSettings = (open: boolean) => {
    settingsForm.hidden = !open;
    settingsToggle.setAttribute('aria-expanded', String(open));
    if (open) $('set-speed').focus();
  };
  settingsToggle.addEventListener('click', () => {
    credits.hide();
    showSettings(settingsForm.hidden === true);
  });
  const credits = createCredits(() => {
    showSettings(false);
    panel.hide();
  });

  // A pointer click on a speed button hands the keyboard straight back to the view.
  $('speed').addEventListener('mousedown', (e) => e.preventDefault());
  $('speed').addEventListener('click', (e) => {
    if (e.detail > 0) canvas.focus({ preventScroll: true });
  });

  // Ring showing where a click-to-stroll is heading.
  const ring = new Mesh(
    new RingGeometry(RADIUS * 0.55, RADIUS * 0.75, 40).rotateX(-Math.PI / 2),
    new MeshBasicMaterial({ color: '#ffd9a0', transparent: true, opacity: 0.8, depthWrite: false }),
  );
  ring.visible = false;
  scene.add(ring);
  const raycaster = new Raycaster();

  bindInput(canvas, {
    active: () => started,
    keys: walker.keys,
    drag: (dx, dy) => {
      hint.dismiss();
      walker.drag(dx, dy);
    },
    swipe: (dx, dy) => {
      hint.dismiss();
      pause();
      walker.swipe(dx, dy);
    },
    pinch: (d) => walker.pinch(d),
    click: (x, y) => {
      showSettings(false);
      raycaster.setFromCamera(new Vector2((x / innerWidth) * 2 - 1, 1 - (y / innerHeight) * 2), camera);
      const target = collision.groundAt(raycaster.ray.origin, raycaster.ray.direction, 60);
      if (!target) return;
      hint.dismiss();
      pause();
      walker.strollTo(target);
    },
    speed: stepSpeed,
    escape: () => {
      if (credits.hide()) return;
      if (!settingsForm.hidden) {
        showSettings(false);
        settingsToggle.focus();
      } else if (!panel.hide()) hint.dismiss();
    },
  });

  const begin = $<HTMLButtonElement>('begin');
  const timer = new Timer();
  timer.connect(document); // avoids a huge step after the tab was hidden
  let frames = 0;

  const last = new Vector3().copy(walker.body.feet);
  let strode = 0;
  let stepCooldown = 0;
  let walkSpeed = 1.6;
  const step = (dt: number) => {
    if (started && walker.keys.size > 0) hint.dismiss();
    runTour(dt);
    walker.update(dt);
    // a soft footfall tied to walking speed and floor type; jumps between stops are silent
    const moved = Math.hypot(walker.body.feet.x - last.x, walker.body.feet.z - last.z);
    last.copy(walker.body.feet);
    stepCooldown = Math.max(0, stepCooldown - dt);
    if (dt > 0 && moved < 1) {
      strode += moved;
      if (moved > 1e-4) walkSpeed = walkSpeed * 0.7 + (moved / dt) * 0.3;
    }
    const stride = 0.85 + Math.min(walkSpeed, 4.5) * 0.14;
    if (strode >= stride && stepCooldown <= 0) {
      strode = 0;
      stepCooldown = 0.24;
      sound.step(walkSpeed, detectFloor(walker.body.feet, environment.indoor));
    }
    sound.update(dt, environment.indoor, environment.shade);
    if (!settings.reducedMotion) treeWind.value += dt;
    environment.update(camera, collision, dt, settings.reducedMotion);
    markers.update(camera, collision, dt);
    minimap.update(walker.body.feet, walker.yaw, current);
    ring.visible = walker.target3 !== null;
    if (walker.target3) ring.position.copy(walker.target3).y += 0.02;
  };

  step(0);
  await environment.prepare(camera);
  renderer.setAnimationLoop((time) => {
    timer.update(time);
    step(Math.min(timer.getDelta(), 0.25));
    renderer.render(scene, camera);
    frames++;
  });

  $('load').hidden = true;
  begin.textContent = 'Begin';
  begin.disabled = false;
  begin.focus();
  begin.addEventListener('click', () => {
    started = true;
    sound.start();
    $('start').hidden = true;
    $('hud').hidden = false;
    hint.show();
    canvas.focus();
  });

  if (import.meta.env.DEV) {
    installDevHooks({ walker, camera, canvas, renderer, scene, environment, tour, frames: () => frames, cutToStop, world: collision, findPath });
  }
}

main().catch(showError);
