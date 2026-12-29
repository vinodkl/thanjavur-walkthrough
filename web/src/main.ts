import './style.css';
import { Mesh, MeshBasicMaterial, PerspectiveCamera, Raycaster, RingGeometry, Scene, Timer, Vector2, Vector3 } from 'three';
import { RADIUS } from './collision.ts';
import { blenderToThree } from './coords.ts';
import { installDevHooks } from './dev.ts';
import { createEnvironment, createRenderer } from './environment.ts';
import { bindInput } from './input.ts';
import { loadAll } from './loaders.ts';
import { createMarkers } from './markers.ts';
import { createMinimap } from './minimap.ts';
import { createPanel } from './panel.ts';
import { bindSettings, loadSettings } from './settings.ts';
import type { Stop } from './tourData.ts';
import { FOV, Walker, type Pose } from './walker.ts';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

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
  bindSettings(settings);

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

  const { tour, temple, collision } = await loadAll(renderer);
  scene.add(temple);
  const environment = createEnvironment(scene, temple, renderer);
  const walker = new Walker(collision, camera, settings);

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
    if (!(smooth && !settings.reducedMotion && walker.glideTo(to, () => {}))) fadeJump(to);
  };
  /** Arrives at a stop at once, with no fade (used by the dev hooks). */
  const cutToStop = (index: number) => {
    clearTimeout(fading);
    $('fade').classList.remove('on');
    setStop(index);
    walker.jumpTo(pose(tour.stops[index]!));
  };
  $<HTMLButtonElement>('prev').disabled = true;
  $('prev').addEventListener('click', () => goToStop(current - 1, true));
  $('next').addEventListener('click', () => goToStop(current + 1, true));

  const panel = createPanel();
  const markers = createMarkers($('markers'), tour.highlights, panel.show);
  const minimap = createMinimap($('map'), tour, (i) => goToStop(i, false));

  const settingsForm = $('settings');
  const settingsToggle = $('settings-toggle');
  const showSettings = (open: boolean) => {
    settingsForm.hidden = !open;
    settingsToggle.setAttribute('aria-expanded', String(open));
    if (open) $('set-speed').focus();
  };
  settingsToggle.addEventListener('click', () => showSettings(settingsForm.hidden === true));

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
    drag: (dx, dy) => walker.drag(dx, dy),
    swipe: (dx, dy) => walker.swipe(dx, dy),
    pinch: (d) => walker.pinch(d),
    click: (x, y) => {
      showSettings(false);
      raycaster.setFromCamera(new Vector2((x / innerWidth) * 2 - 1, 1 - (y / innerHeight) * 2), camera);
      const target = collision.groundAt(raycaster.ray.origin, raycaster.ray.direction, 60);
      if (target) walker.strollTo(target);
    },
    escape: () => {
      if (!settingsForm.hidden) {
        showSettings(false);
        settingsToggle.focus();
      } else panel.hide();
    },
  });

  const begin = $<HTMLButtonElement>('begin');
  const timer = new Timer();
  timer.connect(document); // avoids a huge step after the tab was hidden
  let frames = 0;

  const step = (dt: number) => {
    walker.update(dt);
    environment.update(camera, collision, dt);
    markers.update(camera, collision, dt);
    minimap.update(walker.body.feet, walker.yaw, current);
    ring.visible = walker.target3 !== null;
    if (walker.target3) ring.position.copy(walker.target3).y += 0.02;
  };

  step(0);
  await renderer.compileAsync(scene, camera);
  renderer.setAnimationLoop((time) => {
    timer.update(time);
    step(Math.min(timer.getDelta(), 0.25));
    renderer.render(scene, camera);
    frames++;
  });

  begin.textContent = 'Begin';
  begin.disabled = false;
  begin.focus();
  begin.addEventListener('click', () => {
    started = true;
    $('start').hidden = true;
    $('hud').hidden = false;
    canvas.focus();
  });

  if (import.meta.env.DEV) {
    installDevHooks({ walker, camera, canvas, renderer, environment, tour, frames: () => frames, cutToStop });
  }
}

main().catch(showError);
