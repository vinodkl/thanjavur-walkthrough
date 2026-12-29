/** First-visit trackpad hint: shown once after Begin, dismissed on first use, remembered in localStorage. */
const KEY = 'thanjavur-walk-hint';

export function createHint() {
  const el = document.getElementById('hint') as HTMLElement;
  const close = document.getElementById('hint-close') as HTMLButtonElement;
  let seen = false;
  try {
    seen = localStorage.getItem(KEY) === '1';
  } catch {
    // Storage may be blocked; show for this visit.
  }

  const dismiss = (): boolean => {
    if (seen && el.hidden) return false;
    seen = true;
    el.hidden = true;
    try {
      localStorage.setItem(KEY, '1');
    } catch {
      // Not persisted; still dismissed for this session.
    }
    return true;
  };

  close.addEventListener('click', dismiss);

  return {
    /** Reveals the hint if the visitor has not already used the controls. */
    show(): void {
      if (!seen) el.hidden = false;
    },
    dismiss,
  };
}
