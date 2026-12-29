export interface Settings { speed: number; look: number; invert: boolean; reducedMotion: boolean }

const KEY = 'thanjavur-walk-settings';
// Multiples of the original walking pace. Bump VERSION if that scale or its default changes again.
export const SPEED = { min: 0.5, max: 5, step: 0.5, default: 2 };
const VERSION = 2;

const clampSpeed = (speed: number) => Math.min(SPEED.max, Math.max(SPEED.min, speed));

export function loadSettings(): Settings {
  const settings: Settings = {
    speed: SPEED.default,
    look: 1,
    invert: false,
    reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
  };
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<Settings> & { version?: number };
    // A speed saved before VERSION 2 is dropped once, so returning visitors get the faster default.
    if (saved.version === VERSION && typeof saved.speed === 'number') settings.speed = clampSpeed(saved.speed);
    if (typeof saved.look === 'number') settings.look = Math.min(2, Math.max(0.4, saved.look));
    if (typeof saved.invert === 'boolean') settings.invert = saved.invert;
    if (typeof saved.reducedMotion === 'boolean') settings.reducedMotion = saved.reducedMotion;
  } catch {
    // Storage may be blocked; defaults are fine.
  }
  return settings;
}

/** Wires the Settings form and the on-screen speed control to the same value. */
export function bindSettings(settings: Settings) {
  const speed = document.querySelector<HTMLInputElement>('#set-speed')!;
  const look = document.querySelector<HTMLInputElement>('#set-look')!;
  const invert = document.querySelector<HTMLInputElement>('#set-invert')!;
  const motion = document.querySelector<HTMLInputElement>('#set-motion')!;
  speed.min = String(SPEED.min);
  speed.max = String(SPEED.max);
  speed.step = String(SPEED.step);
  speed.value = String(settings.speed);
  const readout = document.querySelector<HTMLElement>('#speed-value')!;
  const slower = document.querySelector<HTMLButtonElement>('#speed-down')!;
  const faster = document.querySelector<HTMLButtonElement>('#speed-up')!;
  const showSpeed = () => {
    const text = `${settings.speed}x`;
    if (readout.textContent !== text) readout.textContent = text;
    speed.setAttribute('aria-valuetext', text);
    // aria-disabled rather than disabled, so a keyboard user keeps focus at either end.
    slower.setAttribute('aria-disabled', String(settings.speed <= SPEED.min));
    faster.setAttribute('aria-disabled', String(settings.speed >= SPEED.max));
  };
  look.value = String(settings.look);
  invert.checked = settings.invert;
  motion.checked = settings.reducedMotion;
  const apply = () => {
    settings.speed = Number(speed.value);
    settings.look = Number(look.value);
    settings.invert = invert.checked;
    settings.reducedMotion = motion.checked;
    document.documentElement.classList.toggle('reduced-motion', settings.reducedMotion);
    showSpeed();
  };
  const save = () => {
    try {
      localStorage.setItem(KEY, JSON.stringify({ ...settings, version: VERSION }));
    } catch {
      // Not persisted; still applied.
    }
  };
  apply();
  const form = document.querySelector<HTMLFormElement>('#settings')!;
  form.addEventListener('submit', (e) => e.preventDefault());
  form.addEventListener('input', () => {
    apply();
    save();
  });

  const stepSpeed = (direction: -1 | 1) => {
    speed.value = String(clampSpeed(settings.speed + direction * SPEED.step));
    apply();
    save();
  };
  slower.addEventListener('click', () => stepSpeed(-1));
  faster.addEventListener('click', () => stepSpeed(1));
  return { stepSpeed };
}
