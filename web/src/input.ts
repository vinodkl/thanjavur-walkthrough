import { PressTracker } from './clickDrag.ts';

export interface InputHandlers {
  active(): boolean;
  drag(dx: number, dy: number): void;
  click(x: number, y: number): void;
  swipe(dx: number, dy: number): void;
  pinch(deltaY: number): void;
  keys: Set<string>;
  speed(direction: -1 | 1): void;
  escape(): void;
}

const MOVE_KEYS = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ShiftLeft', 'ShiftRight']);

export function bindInput(canvas: HTMLCanvasElement, on: InputHandlers): void {
  const press = new PressTracker();
  let lastX = 0;
  let lastY = 0;

  canvas.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 || !on.active()) return;
    canvas.focus({ preventScroll: true });
    canvas.setPointerCapture(e.pointerId);
    press.down(e.clientX, e.clientY, e.timeStamp);
    lastX = e.clientX;
    lastY = e.clientY;
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!press.active || !press.move(e.clientX, e.clientY)) return;
    canvas.classList.add('dragging');
    on.drag(e.clientX - lastX, e.clientY - lastY);
    lastX = e.clientX;
    lastY = e.clientY;
  });
  canvas.addEventListener('pointerup', (e) => {
    canvas.classList.remove('dragging');
    if (press.up(e.clientX, e.clientY, e.timeStamp) === 'click') on.click(e.clientX, e.clientY);
  });
  canvas.addEventListener('pointercancel', () => {
    canvas.classList.remove('dragging');
    press.cancel();
  });

  // On window, not the canvas, so swiping over a marker still walks. Everything is cancelled
  // (no page zoom, scroll or back/forward swipe) except vertical scrolling inside a panel.
  window.addEventListener(
    'wheel',
    (e) => {
      const inPanel = e.target instanceof Element && e.target.closest('#panel, #credits, #settings, .screen') !== null;
      if (inPanel && !e.ctrlKey && Math.abs(e.deltaY) >= Math.abs(e.deltaX)) return;
      e.preventDefault();
      if (inPanel || !on.active()) return;
      const unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1;
      const clamp = (v: number, max: number) => Math.max(-max, Math.min(max, v * unit));
      // Chrome and Firefox report a trackpad pinch as a wheel event with ctrlKey.
      if (e.ctrlKey) on.pinch(clamp(e.deltaY, 30));
      else on.swipe(clamp(e.deltaX, 120), clamp(e.deltaY, 120));
    },
    { passive: false },
  );

  // Safari reports pinch as gesture events instead.
  let scale = 1;
  for (const type of ['gesturestart', 'gesturechange', 'gestureend']) {
    window.addEventListener(
      type,
      (e) => {
        e.preventDefault();
        const next = (e as Event & { scale: number }).scale;
        if (type === 'gesturechange' && on.active()) on.pinch(Math.log(scale / next) / 0.006);
        scale = type === 'gestureend' ? 1 : next;
      },
      { passive: false },
    );
  }

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') on.escape();
    if (e.metaKey || e.ctrlKey || e.altKey || !on.active()) return;
    if (e.code === 'BracketLeft' || e.code === 'BracketRight') {
      e.preventDefault();
      on.speed(e.code === 'BracketLeft' ? -1 : 1);
      return;
    }
    if (!MOVE_KEYS.has(e.code)) return;
    // Arrows belong to sliders and to scrolling a panel when one of those has focus.
    if (e.target instanceof Element && e.target.closest('#panel, #credits, #settings')) return;
    e.preventDefault();
    on.keys.add(e.code);
  });
  window.addEventListener('keyup', (e) => on.keys.delete(e.code));
  window.addEventListener('blur', () => on.keys.clear());
}
