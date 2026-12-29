import { describe, expect, it } from 'vitest';
import { CLICK_MAX_MS, CLICK_SLOP_PX, PressTracker } from '../../src/clickDrag.ts';

const press = () => {
  const t = new PressTracker();
  t.down(100, 100, 0);
  return t;
};

describe('click versus drag', () => {
  it('treats a short, still press as a click, allowing trackpad jitter', () => {
    expect(press().up(100, 100, 90)).toBe('click');
    expect(press().up(100 + CLICK_SLOP_PX, 100, 90)).toBe('click');
  });
  it('treats movement beyond the slop as a drag', () => {
    expect(press().up(100 + CLICK_SLOP_PX + 1, 100, 90)).toBe('drag');
  });
  it('stays a drag after returning to the start', () => {
    const t = press();
    expect(t.move(160, 100)).toBe(true);
    expect(t.up(100, 100, 90)).toBe('drag');
  });
  it('does not treat a long hold as a click', () => {
    expect(press().up(100, 100, CLICK_MAX_MS + 1)).toBe('drag');
  });
  it('ignores a release without a press or after cancel', () => {
    expect(new PressTracker().up(0, 0, 0)).toBe('none');
    const t = press();
    t.cancel();
    expect(t.up(100, 100, 10)).toBe('none');
  });
});
