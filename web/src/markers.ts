import { PerspectiveCamera, Vector3 } from 'three';
import type { CollisionWorld } from './collision.ts';
import { blenderToThree } from './coords.ts';
import { DEFAULT_RANGE, type Highlight } from './tourData.ts';

const SURFACE_MARGIN = 0.3; // a marker may sit on the surface it describes

export function createMarkers(host: HTMLElement, highlights: Highlight[], open: (h: Highlight, from: HTMLElement) => void) {
  const markers = highlights.map((highlight) => {
    const button = document.createElement('button');
    button.className = 'marker';
    button.hidden = true;
    button.dataset.id = highlight.id;
    button.setAttribute('aria-label', highlight.title);
    const label = document.createElement('span');
    label.textContent = highlight.title;
    button.append(label);
    button.addEventListener('click', () => open(highlight, button));
    host.append(button);
    return { button, position: new Vector3(...blenderToThree(highlight.position)), range: highlight.range, clear: false };
  });

  const direction = new Vector3();
  const projected = new Vector3();
  let sinceCheck = Infinity;

  return {
    update(camera: PerspectiveCamera, world: CollisionWorld, dt: number): void {
      sinceCheck += dt;
      const check = sinceCheck > 0.1;
      if (check) sinceCheck = 0;
      camera.updateMatrixWorld();
      for (const marker of markers) {
        const distance = camera.position.distanceTo(marker.position);
        if (check) {
          direction.subVectors(marker.position, camera.position).normalize();
          marker.clear = distance <= marker.range && world.raycast(camera.position, direction, distance) >= distance - SURFACE_MARGIN;
        }
        projected.copy(marker.position).project(camera);
        const visible = marker.clear && projected.z < 1 && Math.abs(projected.x) < 1 && Math.abs(projected.y) < 1;
        marker.button.hidden = !visible;
        marker.button.classList.toggle('distant', distance > DEFAULT_RANGE);
        if (visible) {
          const x = ((projected.x + 1) / 2) * host.clientWidth;
          const y = ((1 - projected.y) / 2) * host.clientHeight;
          marker.button.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
        }
      }
    },
  };
}
