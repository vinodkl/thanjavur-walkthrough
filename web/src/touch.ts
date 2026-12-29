/**
 * Everything a phone or tablet needs that a laptop does not: the walking joystick, the `touch` class that
 * switches the layout and wording, and keeping sound alive across a trip to the background.
 * A laptop with a touch screen gets all this only once its screen has been touched.
 */
const DEAD = 0.14; // share of the stick's reach that does nothing

/** Adds `touch` to <html> at once on phones and tablets, otherwise at the first touch. */
export function watchForTouch(onTouch: () => void): void {
  const switchOn = () => {
    removeEventListener('pointerdown', first, true);
    document.documentElement.classList.add('touch');
    onTouch();
  };
  const first = (e: PointerEvent) => {
    if (e.pointerType === 'touch') switchOn();
  };
  if (matchMedia('(hover: none) and (pointer: coarse)').matches) switchOn();
  else addEventListener('pointerdown', first, true);
}

export interface Push {
  /** Each -1 to 1: right and forward. */
  right: number;
  ahead: number;
  /** 0 to 1, how hard, after the dead zone. */
  strength: number;
}

export function createJoystick(el: HTMLElement) {
  const knob = el.querySelector<HTMLElement>('span')!;
  let finger: number | null = null;
  let push: Push | null = null;
  let centreX = 0;
  let centreY = 0;
  let reach = 1;

  const release = () => {
    finger = null;
    push = null;
    el.classList.remove('held');
    knob.style.transform = '';
  };
  const move = (e: PointerEvent) => {
    let x = (e.clientX - centreX) / reach;
    let y = (e.clientY - centreY) / reach;
    const length = Math.hypot(x, y);
    if (length > 1) {
      x /= length;
      y /= length;
    }
    knob.style.transform = `translate(${x * reach}px, ${y * reach}px)`;
    const strength = (Math.min(1, length) - DEAD) / (1 - DEAD);
    push = strength > 0 ? { right: x / Math.min(1, length), ahead: -y / Math.min(1, length), strength } : null;
  };

  el.addEventListener('pointerdown', (e) => {
    if (finger !== null) return;
    e.preventDefault();
    finger = e.pointerId;
    // captured, so that a finger sliding off the pad keeps steering until it is lifted
    el.setPointerCapture(e.pointerId);
    const box = el.getBoundingClientRect();
    centreX = box.left + box.width / 2;
    centreY = box.top + box.height / 2;
    reach = box.width * 0.36;
    el.classList.add('held');
    move(e);
  });
  el.addEventListener('pointermove', (e) => {
    if (e.pointerId === finger) move(e);
  });
  for (const type of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) {
    el.addEventListener(type, (e) => {
      if (e.pointerId === finger) release();
    });
  }
  el.addEventListener('contextmenu', (e) => e.preventDefault());
  // the pad moves under the thumb when the phone is turned, and nothing is held in the background
  for (const type of ['resize', 'blur', 'orientationchange']) addEventListener(type, release);
  document.addEventListener('visibilitychange', release);

  return {
    get push(): Push | null {
      return push;
    },
    release,
  };
}

/**
 * Silences audio while the page is hidden and brings it back afterwards. iOS may leave the audio
 * "interrupted" until the next touch, so that is asked for too. Call before the first sound starts.
 */
export function keepAudioInStep(): void {
  if (!window.AudioContext) return;
  const made: AudioContext[] = [];
  window.AudioContext = class extends window.AudioContext {
    constructor(options?: AudioContextOptions) {
      super(options);
      made.push(this);
    }
  };
  const wake = () => {
    for (const context of made) if (context.state !== 'running' && !document.hidden) void context.resume();
  };
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) for (const context of made) void context.suspend();
    else wake();
  });
  for (const type of ['touchend', 'click']) addEventListener(type, wake, true);
}

/**
 * Browsers send `click` only for the first finger down, so with a thumb on the joystick no button or story dot
 * would answer. This clicks for the other fingers.
 */
export function tapWithOtherFingers(): void {
  const downs = new Map<number, { target: Element; x: number; y: number }>();
  let done: { target: Element; at: number } | null = null;
  const pressable = (t: EventTarget | null) => (t instanceof Element ? t.closest('button, a, #map .stop') : null);
  addEventListener('pointerdown', (e) => {
    const target = pressable(e.target);
    // the joystick and the view have their own handling
    if (e.pointerType === 'touch' && !e.isPrimary && target) downs.set(e.pointerId, { target, x: e.clientX, y: e.clientY });
  });
  addEventListener('pointercancel', (e) => downs.delete(e.pointerId));
  addEventListener('pointerup', (e) => {
    const down = downs.get(e.pointerId);
    downs.delete(e.pointerId);
    if (!down || pressable(e.target) !== down.target || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 12) return;
    done = { target: down.target, at: e.timeStamp };
    down.target.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }));
  });
  // should a browser send its own click after all, it must not count twice
  addEventListener(
    'click',
    (e) => {
      if (e.isTrusted && done && pressable(e.target) === done.target && e.timeStamp - done.at < 600) {
        e.stopImmediatePropagation();
        e.preventDefault();
      }
    },
    true,
  );
}
