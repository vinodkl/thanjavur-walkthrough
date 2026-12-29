import { headingDegrees, threeToBlender } from './coords.ts';
import type { Tour } from './tourData.ts';

const NS = 'http://www.w3.org/2000/svg';

function svg(tag: string, attributes: Record<string, string | number>): SVGElement {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attributes)) el.setAttribute(k, String(v));
  return el;
}

/** North-up map in Blender X/Y metres (SVG y grows downward, so Y is negated). */
export function createMinimap(host: HTMLElement, tour: Tour, jump: (index: number) => void) {
  const { minX, maxX, minY, maxY } = tour.map.bounds;
  const width = maxX - minX;
  const height = maxY - minY;
  const unit = Math.max(width, height) / 200; // about one screen pixel
  const root = svg('svg', { viewBox: `${minX} ${-maxY} ${width} ${height}` });

  for (const footprint of tour.map.footprints) {
    const polygon = svg('polygon', { class: 'foot', points: footprint.polygon.map(([x, y]) => `${x},${-y}`).join(' ') });
    const title = svg('title', {});
    title.textContent = footprint.label;
    polygon.append(title);
    root.append(polygon);
  }

  const stops = tour.stops.map((stop, index) => {
    const g = svg('g', { class: 'stop', role: 'button', tabindex: 0, 'aria-label': `Go to ${stop.title}` });
    g.dataset.id = stop.id;
    const [x, y] = stop.position;
    const title = svg('title', {});
    title.textContent = stop.title;
    // The invisible circle is the generous click target.
    g.append(title, svg('circle', { cx: x, cy: -y, r: 9 * unit, style: 'opacity:0' }), svg('circle', { cx: x, cy: -y, r: 4.5 * unit }));
    g.addEventListener('click', () => jump(index));
    g.addEventListener('keydown', (e) => {
      const key = (e as KeyboardEvent).key;
      if (key !== 'Enter' && key !== ' ') return;
      e.preventDefault();
      jump(index);
    });
    root.append(g);
    return g;
  });

  const you = svg('path', { class: 'you', d: `M0 ${-8 * unit} L${5 * unit} ${6 * unit} L0 ${3 * unit} L${-5 * unit} ${6 * unit} Z` });
  const north = svg('text', { class: 'north', x: minX + 3 * unit, y: -maxY + 12 * unit, 'font-size': 11 * unit });
  north.textContent = 'N';
  root.append(you, north);
  host.replaceChildren(root);

  return {
    update(feet: { x: number; y: number; z: number }, yaw: number, current: number): void {
      const [x, y] = threeToBlender([feet.x, feet.y, feet.z]);
      you.setAttribute('transform', `translate(${x} ${-y}) rotate(${headingDegrees(yaw)})`);
      stops.forEach((g, i) => g.classList.toggle('current', i === current));
    },
  };
}
