export type Quality = 'full' | 'light';

/** Picks full or light quality once at startup, with ?quality=full|light override. */
function detectQuality(): Quality {
  if (typeof window === 'undefined') return 'full';
  const override = new URLSearchParams(window.location.search).get('quality');
  if (override === 'full' || override === 'light') return override;
  const coarseNoHover =
    typeof window.matchMedia === 'function' && window.matchMedia('(pointer: coarse) and (hover: none)').matches;
  const memory = (navigator as Navigator & { deviceMemory?: number }).deviceMemory;
  const lowMemory = typeof memory === 'number' && memory <= 4;
  return coarseNoHover || lowMemory ? 'light' : 'full';
}

export const QUALITY: Quality = detectQuality();
