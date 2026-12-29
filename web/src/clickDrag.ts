/** A press is a click only if it stayed put and was brief; anything else is a drag (look). */
export const CLICK_SLOP_PX = 6;
export const CLICK_MAX_MS = 500;

export class PressTracker {
  private startX = 0;
  private startY = 0;
  private startTime = 0;
  private travelled = false;
  active = false;

  down(x: number, y: number, time: number): void {
    this.startX = x;
    this.startY = y;
    this.startTime = time;
    this.travelled = false;
    this.active = true;
  }

  /** Returns true once the press has become a drag. Returning to the start does not undo it. */
  move(x: number, y: number): boolean {
    if (this.active && Math.hypot(x - this.startX, y - this.startY) > CLICK_SLOP_PX) this.travelled = true;
    return this.travelled;
  }

  up(x: number, y: number, time: number): 'click' | 'drag' | 'none' {
    if (!this.active) return 'none';
    this.move(x, y);
    this.active = false;
    return this.travelled || time - this.startTime > CLICK_MAX_MS ? 'drag' : 'click';
  }

  cancel(): void {
    this.active = false;
  }
}
