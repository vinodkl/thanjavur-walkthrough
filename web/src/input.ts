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
  // Each finger (or the mouse) on the view is followed on its own, so that a thumb on the joystick
  // never disturbs the one that is looking round.
  interface Finger { press: PressTracker; x: number; y: number; slop: number; touch: boolean; pinched: boolean }
  const fingers = new Map<number, Finger>();
  const touching = () => [...fingers.values()].filter((f) => f.touch);
  let spread = 0; // distance between two fingers, 0 when not pinching
  const apart = () => {
    const [a, b] = touching();
    return Math.hypot(a!.x - b!.x, a!.y - b!.y);
  };
  const lift = (id: number) => {
    fingers.delete(id);
    spread = touching().length >= 2 ? apart() : 0;
    if (fingers.size === 0) canvas.classList.remove('dragging');
  };

  canvas.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 || !on.active()) return;
    canvas.focus({ preventScroll: true });
    canvas.setPointerCapture(e.pointerId);
    const touch = e.pointerType === 'touch';
    // a fingertip wobbles more than a mouse: scaling the positions doubles the allowance for a tap
    const slop = touch ? 0.5 : 1;
    const press = new PressTracker();
    press.down(e.clientX * slop, e.clientY * slop, e.timeStamp);
    fingers.set(e.pointerId, { press, x: e.clientX, y: e.clientY, slop, touch, pinched: false });
    if (touch && touching().length >= 2) {
      spread = apart();
      for (const finger of touching()) finger.pinched = true;
    }
  });
  canvas.addEventListener('pointermove', (e) => {
    const finger = fingers.get(e.pointerId);
    if (!finger) return;
    if (spread > 0 && finger.touch) {
      finger.x = e.clientX;
      finger.y = e.clientY;
      const next = apart();
      if (next > 1) {
        on.pinch(Math.log(spread / next) / 0.006);
        spread = next;
      }
      return;
    }
    if (!finger.press.move(e.clientX * finger.slop, e.clientY * finger.slop)) return;
    canvas.classList.add('dragging');
    on.drag(e.clientX - finger.x, e.clientY - finger.y);
    finger.x = e.clientX;
    finger.y = e.clientY;
  });
  canvas.addEventListener('pointerup', (e) => {
    const finger = fingers.get(e.pointerId);
    if (!finger) return;
    const kind = finger.press.up(e.clientX * finger.slop, e.clientY * finger.slop, e.timeStamp);
    lift(e.pointerId);
    if (kind === 'click' && !finger.pinched) on.click(e.clientX, e.clientY);
  });
  for (const type of ['pointercancel', 'lostpointercapture'] as const) {
    canvas.addEventListener(type, (e) => lift(e.pointerId));
  }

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
        // iOS sends these for fingers too, which are already handled above as pointers.
        if (type === 'gesturechange' && on.active() && fingers.size === 0) on.pinch(Math.log(scale / next) / 0.006);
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
