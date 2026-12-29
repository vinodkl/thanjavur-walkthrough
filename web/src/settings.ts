export interface Settings { speed: number; look: number; invert: boolean; reducedMotion: boolean }

const KEY = 'thanjavur-walk-settings';

export function loadSettings(): Settings {
  const settings: Settings = {
    speed: 1,
    look: 1,
    invert: false,
    reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
  };
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<Settings>;
    if (typeof saved.speed === 'number') settings.speed = Math.min(2, Math.max(0.5, saved.speed));
    if (typeof saved.look === 'number') settings.look = Math.min(2, Math.max(0.4, saved.look));
    if (typeof saved.invert === 'boolean') settings.invert = saved.invert;
    if (typeof saved.reducedMotion === 'boolean') settings.reducedMotion = saved.reducedMotion;
  } catch {
    // Storage may be blocked; defaults are fine.
  }
  return settings;
}

export function bindSettings(settings: Settings): void {
  const speed = document.querySelector<HTMLInputElement>('#set-speed')!;
  const look = document.querySelector<HTMLInputElement>('#set-look')!;
  const invert = document.querySelector<HTMLInputElement>('#set-invert')!;
  const motion = document.querySelector<HTMLInputElement>('#set-motion')!;
  speed.value = String(settings.speed);
  look.value = String(settings.look);
  invert.checked = settings.invert;
  motion.checked = settings.reducedMotion;
  const apply = () => {
    settings.speed = Number(speed.value);
    settings.look = Number(look.value);
    settings.invert = invert.checked;
    settings.reducedMotion = motion.checked;
    document.documentElement.classList.toggle('reduced-motion', settings.reducedMotion);
  };
  apply();
  const form = document.querySelector<HTMLFormElement>('#settings')!;
  form.addEventListener('submit', (e) => e.preventDefault());
  form.addEventListener('input', () => {
    apply();
    try {
      localStorage.setItem(KEY, JSON.stringify(settings));
    } catch {
      // Not persisted; still applied.
    }
  });
}
