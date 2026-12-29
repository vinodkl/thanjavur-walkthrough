/**
 * A velocity that decays exponentially, integrated exactly so that a swipe covers the same
 * distance at any frame rate. An impulse of `amount` travels `amount` in total, unless capped.
 */
export class Glide {
  velocity = 0;

  push(amount: number, tau: number, cap: number): void {
    // A swipe the opposite way should answer at once rather than first cancel the old glide.
    if (amount * this.velocity < 0) this.velocity = 0;
    this.velocity = Math.max(-cap, Math.min(cap, this.velocity + amount / tau));
  }

  step(dt: number, tau: number): number {
    const decay = Math.exp(-dt / tau);
    const distance = this.velocity * tau * (1 - decay);
    this.velocity *= decay;
    if (Math.abs(this.velocity) < 0.005) this.velocity = 0;
    return distance;
  }

  stop(): void {
    this.velocity = 0;
  }
}
