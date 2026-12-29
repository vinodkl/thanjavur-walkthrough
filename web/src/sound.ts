/**
 * All sound is synthesised here in code: no audio files to download or license.
 * Outside: light stereo wind and varied South Indian morning birds.
 * Inside: a quieter low stone room tone and a gentle hall echo.
 * Also: a rare distant bronze temple bell, and soft footsteps tied to walking speed and floor surface.
 * Silent until the visitor's first click; mute and volume are remembered in localStorage.
 */

const KEY = 'thanjavur-walk-sound';

export type FloorSurface = 'stone' | 'brick' | 'grass';
export type BirdSpecies = 'koel' | 'bulbul' | 'dove' | 'myna';

const SPECIES: readonly BirdSpecies[] = ['koel', 'bulbul', 'dove', 'myna'];

const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

/** Deterministic PRNG (Mulberry32) so noise buffers and offline renders stay clean and repeatable. */
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Generates a seamless looping stereo noise buffer with equal-power overlap-add crossfading
 * across the wrap boundary, zero DC offset, and normalized RMS. No click or level jump at loop ends.
 */
function makeSeamlessNoise(
  context: BaseAudioContext,
  seconds: number,
  seed: number,
  colour: 'pink' | 'brown',
): AudioBuffer {
  const sr = context.sampleRate;
  const length = Math.round(sr * seconds);
  const fade = Math.round(sr * Math.min(1.5, seconds * 0.2));
  const warmup = Math.round(sr * 0.4);
  const total = warmup + length + fade;
  const buffer = context.createBuffer(2, length, sr);
  const rand = mulberry32(seed);

  for (let ch = 0; ch < 2; ch++) {
    const raw = new Float32Array(length + fade);
    // Paul Kellet pink filter state / simple 1-pole brown state
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    let brown = 0;

    for (let i = 0; i < total; i++) {
      const white = rand() * 2 - 1;
      let sample: number;
      if (colour === 'pink') {
        b0 = 0.99886 * b0 + white * 0.0555179;
        b1 = 0.99332 * b1 + white * 0.0750759;
        b2 = 0.96900 * b2 + white * 0.1538520;
        b3 = 0.86650 * b3 + white * 0.3104856;
        b4 = 0.55000 * b4 + white * 0.5329522;
        b5 = -0.7616 * b5 - white * 0.0168980;
        sample = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.11;
        b6 = white * 0.115926;
      } else {
        brown = brown * 0.985 + white * 0.055;
        sample = brown;
      }
      if (i >= warmup) raw[i - warmup] = sample;
    }

    const out = buffer.getChannelData(ch);
    for (let i = 0; i < length; i++) out[i] = raw[i]!;
    // Equal-power wrap: tail[0] continues seamlessly from raw[length - 1]
    for (let i = 0; i < fade; i++) {
      const phase = (i / fade) * (Math.PI * 0.5);
      const tailGain = Math.cos(phase);
      const headGain = Math.sin(phase);
      out[i] = raw[length + i]! * tailGain + raw[i]! * headGain;
    }

    // Remove DC and normalize RMS to 0.25 so downstream gains are well-calibrated
    let mean = 0;
    for (let i = 0; i < length; i++) mean += out[i]!;
    mean /= length;
    let sumSq = 0;
    for (let i = 0; i < length; i++) {
      const v = out[i]! - mean;
      out[i] = v;
      sumSq += v * v;
    }
    const rms = Math.sqrt(sumSq / length) || 1;
    const scale = 0.25 / rms;
    for (let i = 0; i < length; i++) out[i] = out[i]! * scale;
  }

  return buffer;
}

/**
 * Generates a realistic stereo impulse response for a tall carved-granite temple hall:
 * soft onset (no click), sparse early wall reflections, and a warm frequency-damped diffuse tail.
 */
function makeHallImpulse(context: BaseAudioContext, seed: number): AudioBuffer {
  const sr = context.sampleRate;
  const seconds = 2.2;
  const length = Math.round(sr * seconds);
  const buffer = context.createBuffer(2, length, sr);
  const rand = mulberry32(seed);
  const fadeIn = Math.round(sr * 0.008);

  // Distinct early granite reflections [timeSec, leftGain, rightGain]
  const early: readonly [number, number, number][] = [
    [0.019, 0.36, 0.14],
    [0.029, 0.13, 0.32],
    [0.043, 0.27, 0.18],
    [0.058, 0.15, 0.24],
    [0.074, 0.20, 0.14],
    [0.092, 0.12, 0.17],
  ];

  for (let ch = 0; ch < 2; ch++) {
    const out = buffer.getChannelData(ch);
    let lpLow = 0;
    let lpMid = 0;
    for (let i = 0; i < length; i++) {
      const t = i / sr;
      const white = rand() * 2 - 1;
      // Air + stone absorption: highs fade much faster than warm lows
      lpLow = lpLow * 0.88 + white * 0.12;
      lpMid = lpMid * 0.62 + white * 0.38;
      const envLow = Math.exp(-t * 2.5);
      const envMid = Math.exp(-t * 6.2);
      const onset = i < fadeIn ? Math.sin((i / fadeIn) * (Math.PI * 0.5)) : 1;
      // Smooth tail-out over the last 120 ms so the IR ends at exact zero
      const tailOut = t > seconds - 0.12 ? Math.max(0, (seconds - t) / 0.12) : 1;
      out[i] = (lpLow * envLow * 0.72 + lpMid * envMid * 0.38) * onset * tailOut;
    }

    // Add gently smoothed early reflections (3 ms bell-shaped taps)
    const tapHalf = Math.round(sr * 0.0018);
    for (const [time, gL, gR] of early) {
      const center = Math.round(time * sr);
      const g = (ch === 0 ? gL : gR) * 0.45;
      for (let k = -tapHalf; k <= tapHalf; k++) {
        const idx = center + k;
        if (idx >= 0 && idx < length) {
          const w = 0.5 * (1 + Math.cos((Math.PI * k) / tapHalf));
          out[idx] = out[idx]! + g * w * (rand() * 0.4 + 0.8);
        }
      }
    }
  }

  // Normalize impulse energy so wet reverb gain stays predictable across sample rates
  let energy = 0;
  for (let ch = 0; ch < 2; ch++) {
    const out = buffer.getChannelData(ch);
    for (let i = 0; i < length; i++) energy += out[i]! * out[i]!;
  }
  const norm = 1 / Math.sqrt(energy * 0.5 || 1);
  for (let ch = 0; ch < 2; ch++) {
    const out = buffer.getChannelData(ch);
    for (let i = 0; i < length; i++) out[i] = out[i]! * norm;
  }

  return buffer;
}

/** Master volume curve: default 0.6 -> ~0.64; max 1.0 -> 1.45 (headroom-safe with limiter). */
function levelToGain(level: number, muted: boolean): number {
  if (muted) return 0;
  const clamped = clamp(level, 0, 1);
  return clamped <= 0 ? 0 : Math.pow(clamped, 1.6) * 1.45;
}

export interface SoundEngineOptions {
  seed?: number;
  initialLevel?: number;
  initialMuted?: boolean;
  initialIndoor?: number;
  initialShade?: number;
  ambience?: boolean;
}

/**
 * Core Web Audio sound graph, built on any BaseAudioContext (live AudioContext or OfflineAudioContext).
 * Both the live walkthrough and offline WAV verification run this exact function.
 */
export function createSoundEngine(context: BaseAudioContext, options: SoundEngineOptions = {}) {
  const rand = mulberry32(options.seed ?? 20261229);
  const nextRand = () => rand();
  const nowOf = (at?: number) => (at !== undefined ? at : context.currentTime);

  const gain = (value: number, to?: AudioNode) => {
    const node = context.createGain();
    node.gain.value = value;
    if (to) node.connect(to);
    return node;
  };
  const filter = (type: BiquadFilterType, frequency: number, q: number, to: AudioNode) => {
    const node = context.createBiquadFilter();
    node.type = type;
    node.frequency.value = frequency;
    node.Q.value = q;
    node.connect(to);
    return node;
  };

  // Gentle protective limiter on the master output so overlapping sounds can never clip
  const limiter = context.createDynamicsCompressor();
  limiter.threshold.value = -3;
  limiter.knee.value = 6;
  limiter.ratio.value = 8;
  limiter.attack.value = 0.003;
  limiter.release.value = 0.12;
  limiter.connect(context.destination);

  const initialMaster = levelToGain(options.initialLevel ?? 0.6, options.initialMuted ?? false);
  const master = gain(initialMaster, limiter);

  // Separate bed gates so offline checks can isolate one-shots cleanly while sharing the exact same graph
  const bedGain = options.ambience === false ? 0 : 1;

  // Outside bus: low-pass muffles gently as the visitor walks inside stone walls
  const outsideMuffle = filter('lowpass', 18000, 0.5, master);
  const outside = gain(1, outsideMuffle);
  // Warm air roll-off on the breeze bed so morning wind never hisses in the upper treble
  const outsideBedTone = filter('lowpass', 7200, 0.5, outside);
  const outsideBed = gain(bedGain, outsideBedTone);

  // Inside room tone bus
  const insideBedGate = gain(bedGain, master);
  const inside = gain(0, insideBedGate);

  // Gentle granite hall echo (convolver) fed by footsteps and distant bell
  const echoReturn = gain(0.46, master);
  const echoTone = filter('lowpass', 2300, 0.55, echoReturn);
  const echo = context.createConvolver();
  echo.buffer = makeHallImpulse(context, (options.seed ?? 20261229) + 17);
  echo.connect(echoTone);
  const echoSend = gain(0, echo);

  // Seamless 12-second stereo noise beds (zero loop-end click or level jump)
  const pinkNoise = makeSeamlessNoise(context, 12, (options.seed ?? 20261229) + 3, 'pink');
  const brownNoise = makeSeamlessNoise(context, 12, (options.seed ?? 20261229) + 9, 'brown');

  const startLoop = (buf: AudioBuffer, to: AudioNode, rate = 1, offset = 0) => {
    const source = context.createBufferSource();
    source.buffer = buf;
    source.loop = true;
    source.playbackRate.value = rate;
    source.connect(to);
    source.start(0, offset % buf.duration);
    return source;
  };

  /** Adds a subtle, slow, non-pumping swell to a GainNode's gain AudioParam. */
  const addSwell = (node: GainNode, hz: number, depth: number) => {
    const osc = context.createOscillator();
    osc.type = 'sine';
    osc.frequency.value = hz;
    const amt = gain(depth);
    osc.connect(amt);
    amt.connect(node.gain);
    osc.start(0);
  };

  // --- Outside bed: warm morning breeze + courtyard open air + gentle foliage shimmer ---
  // Target: ~ -26 LUFS at default volume 0.6, calm LRA (~1.5-2.5 LU), stereo width.
  const windGain = gain(0.26, outsideBed);
  const windHp = filter('highpass', 42, 0.55, windGain);
  const windLp = filter('lowpass', 360, 0.48, windHp);
  startLoop(brownNoise, windLp, 0.92, 1.3);
  addSwell(windGain, 0.053, 0.032);
  addSwell(windGain, 0.089, 0.022);

  const airGain = gain(0.095, outsideBed);
  const airBp = filter('bandpass', 920, 0.55, airGain);
  startLoop(pinkNoise, airBp, 1.0, 4.7);
  addSwell(airGain, 0.067, 0.014);

  const leavesGain = gain(0.032, outsideBed);
  const leavesBp = filter('bandpass', 2750, 0.78, leavesGain);
  startLoop(pinkNoise, leavesBp, 1.18, 8.2);
  addSwell(leavesGain, 0.083, 0.006);

  // --- Inside bed: hushed, deep granite hall stillness (7-9 LU quieter than outside) ---
  const roomLowGain = gain(0.135, inside);
  const roomHp = filter('highpass', 38, 0.55, roomLowGain);
  const roomLp = filter('lowpass', 165, 0.6, roomHp);
  startLoop(brownNoise, roomLp, 0.62, 2.9);
  addSwell(roomLowGain, 0.041, 0.009);

  const roomAirGain = gain(0.020, inside);
  const roomMidBp = filter('bandpass', 360, 0.85, roomAirGain);
  startLoop(pinkNoise, roomMidBp, 0.78, 6.4);

  // Helper to apply outdoor/indoor mix cleanly (either immediate at t=0 or smooth cross-fade)
  let currentIndoor = clamp(options.initialIndoor ?? 0, 0, 1);
  let currentShade = clamp(options.initialShade ?? 0, 0, 1);

  const computeMix = (indoor: number, shade: number) => {
    const ind = clamp(indoor, 0, 1);
    const shd = clamp(shade, 0, 1);
    // Equal-power-inspired cross-fade so doorways feel seamless without a volume dip
    const outGain = clamp((1 - ind * 0.94) * (1 - shd * 0.22), 0.055, 1);
    const inGain = Math.sin(ind * Math.PI * 0.5);
    const muffleHz = 420 + (1 - ind) * (1 - ind) * 17580;
    const echoLevel = clamp(ind * 0.72 + shd * 0.16, 0, 0.82);
    return { outGain, inGain, muffleHz, echoLevel };
  };

  const applyMixImmediate = (indoor: number, shade: number, at: number) => {
    const { outGain, inGain, muffleHz, echoLevel } = computeMix(indoor, shade);
    outside.gain.setValueAtTime(outGain, at);
    inside.gain.setValueAtTime(inGain, at);
    outsideMuffle.frequency.setValueAtTime(muffleHz, at);
    echoSend.gain.setValueAtTime(echoLevel, at);
  };
  applyMixImmediate(currentIndoor, currentShade, 0);

  const setMix = (indoor: number, shade: number, at?: number, timeConstant = 0.35) => {
    currentIndoor = clamp(indoor, 0, 1);
    currentShade = clamp(shade, 0, 1);
    const t = nowOf(at);
    const { outGain, inGain, muffleHz, echoLevel } = computeMix(currentIndoor, currentShade);
    if (timeConstant <= 0) {
      applyMixImmediate(currentIndoor, currentShade, t);
    } else {
      outside.gain.setTargetAtTime(outGain, t, timeConstant);
      inside.gain.setTargetAtTime(inGain, t, timeConstant);
      outsideMuffle.frequency.setTargetAtTime(muffleHz, t, timeConstant);
      echoSend.gain.setTargetAtTime(echoLevel, t, timeConstant * 0.85);
    }
  };

  const setMaster = (level: number, muted: boolean, at?: number, timeConstant = 0.08) => {
    const t = nowOf(at);
    const target = levelToGain(level, muted);
    if (timeConstant <= 0) master.gain.setValueAtTime(target, t);
    else master.gain.setTargetAtTime(target, t, timeConstant);
  };

  const setAmbienceEnabled = (enabled: boolean, at?: number) => {
    const t = nowOf(at);
    const v = enabled ? 1 : 0;
    outsideBed.gain.setValueAtTime(v, t);
    insideBedGate.gain.setValueAtTime(v, t);
  };

  /** Schedules a smooth, click-free envelope that ramps cleanly back to exact zero. */
  const envNote = (
    osc: OscillatorNode,
    to: AudioNode,
    at: number,
    length: number,
    peak: number,
    attackFrac = 0.22,
  ) => {
    const env = gain(0, to);
    const attack = Math.max(0.012, Math.min(0.07, length * attackFrac));
    const tail = Math.max(0.02, Math.min(0.08, length * 0.25));
    const mid = Math.max(attack + 0.005, length - tail);
    env.gain.setValueAtTime(0, at);
    env.gain.linearRampToValueAtTime(peak, at + attack);
    env.gain.exponentialRampToValueAtTime(Math.max(0.0001, peak * 0.22), at + mid);
    env.gain.linearRampToValueAtTime(0, at + length);
    osc.connect(env);
    osc.start(at);
    osc.stop(at + length + 0.02);
    return env;
  };

  /** Builds a smooth curved frequency array for organic bird calls (never linear sine beeps). */
  const freqCurve = (points: readonly number[], steps = 24): Float32Array => {
    const curve = new Float32Array(steps);
    const segs = points.length - 1;
    for (let i = 0; i < steps; i++) {
      const u = (i / (steps - 1)) * segs;
      const idx = Math.min(segs - 1, Math.floor(u));
      const f = u - idx;
      // Cosine interpolation for fluid, vocal pitch glides
      const s = 0.5 - 0.5 * Math.cos(f * Math.PI);
      curve[i] = points[idx]! * (1 - s) + points[idx + 1]! * s;
    }
    return curve;
  };

  // --- Varied South Indian early-morning courtyard birds (no electronic beeping) ---
  let lastSpecies = -1;

  const bird = (at?: number, forcedSpecies?: BirdSpecies) => {
    const startAt = nowOf(at) + 0.02;
    let pick: BirdSpecies;
    if (forcedSpecies) {
      pick = forcedSpecies;
    } else {
      let idx = Math.floor(nextRand() * SPECIES.length);
      if (idx === lastSpecies) idx = (idx + 1 + Math.floor(nextRand() * (SPECIES.length - 1))) % SPECIES.length;
      lastSpecies = idx;
      pick = SPECIES[idx]!;
    }

    // Spatial placement & courtyard distance air absorption
    const dist = 0.5 + nextRand() * 0.5; // 1 = closer tree, 0.5 = far across court
    const pan = context.createStereoPanner();
    pan.pan.value = (nextRand() * 1.65 - 0.825);
    pan.connect(outside);
    const air = filter('lowpass', 2400 + dist * 4200, 0.55, pan);
    const voiceBus = gain(0.85 + dist * 0.65, air);

    if (pick === 'koel') {
      // Asian Koel: warm flute-like rising "ku-oo" phrase with gentle 2nd harmonic
      const phrases = 2 + Math.floor(nextRand() * 2);
      let t = startAt;
      let base = 980 + nextRand() * 160;
      for (let p = 0; p < phrases; p++) {
        // Short soft "ku" pickup
        const kuLen = 0.09 + nextRand() * 0.03;
        const ku = context.createOscillator();
        ku.type = 'sine';
        ku.frequency.setValueCurveAtTime(freqCurve([base * 0.94, base * 1.03, base * 0.99]), t, kuLen);
        envNote(ku, voiceBus, t, kuLen, 0.022, 0.3);

        // Long rising "oo" glide
        const ooAt = t + kuLen + 0.055;
        const ooLen = 0.36 + nextRand() * 0.14;
        const oo = context.createOscillator();
        oo.type = 'sine';
        oo.frequency.setValueCurveAtTime(
          freqCurve([base * 0.98, base * 1.06, base * 1.32, base * 1.44, base * 1.39]),
          ooAt,
          ooLen,
        );
        // Subtle vocal shimmer
        const vib = context.createOscillator();
        vib.frequency.value = 6.5 + nextRand() * 2;
        const vibDepth = gain(base * 0.012);
        vib.connect(vibDepth);
        vibDepth.connect(oo.frequency);
        vib.start(ooAt);
        vib.stop(ooAt + ooLen + 0.02);
        envNote(oo, voiceBus, ooAt, ooLen, 0.044, 0.25);

        // Warm 2nd harmonic for natural flute-like syrinx timbre
        const h2 = context.createOscillator();
        h2.type = 'sine';
        h2.frequency.setValueCurveAtTime(
          freqCurve([base * 1.96, base * 2.12, base * 2.64, base * 2.88, base * 2.78]),
          ooAt,
          ooLen,
        );
        envNote(h2, voiceBus, ooAt, ooLen, 0.009, 0.28);

        base *= 1.055; // Koels naturally step higher with each call
        t = ooAt + ooLen + 0.28 + nextRand() * 0.18;
      }
    } else if (pick === 'bulbul') {
      // Red-vented Bulbul / Sunbird: liquid, arched warble with rapid FM vibrato
      const notes = 3 + Math.floor(nextRand() * 3);
      let t = startAt;
      const root = 2150 + nextRand() * 850;
      for (let n = 0; n < notes; n++) {
        const len = 0.085 + nextRand() * 0.095;
        const f0 = root * (0.86 + nextRand() * 0.32);
        const arch = nextRand() < 0.5
          ? [f0 * 0.88, f0 * 1.18, f0 * 1.08, f0 * 0.92]
          : [f0 * 1.12, f0 * 0.92, f0 * 1.06, f0 * 1.22];
        const osc = context.createOscillator();
        osc.type = 'triangle';
        osc.frequency.setValueCurveAtTime(freqCurve(arch), t, len);
        // Rapid syrinx warble (FM)
        const fm = context.createOscillator();
        fm.frequency.value = 28 + nextRand() * 16;
        const fmDepth = gain(f0 * (0.025 + nextRand() * 0.025));
        fm.connect(fmDepth);
        fmDepth.connect(osc.frequency);
        fm.start(t);
        fm.stop(t + len + 0.02);

        const toneLp = filter('lowpass', f0 * 1.7, 0.7, voiceBus);
        envNote(osc, toneLp, t, len, 0.026 + nextRand() * 0.012, 0.22);
        t += len + 0.045 + nextRand() * 0.095;
      }
    } else if (pick === 'dove') {
      // Spotted Dove: gentle low morning "coo-croo-coo" with rolled flutter on middle syllable
      const base = 470 + nextRand() * 95;
      const notes: readonly [number, number, number, boolean][] = [
        [0, 0.24, 0.96, false],
        [0.31, 0.42, 1.07, true],
        [0.80, 0.28, 0.93, false],
      ];
      const warm = filter('lowpass', 1250, 0.6, voiceBus);
      for (const [offset, len, mul, flutter] of notes) {
        const t = startAt + offset;
        const osc = context.createOscillator();
        osc.type = 'sine';
        osc.frequency.setValueCurveAtTime(
          freqCurve([base * mul * 0.96, base * mul * 1.02, base * mul, base * mul * 0.94]),
          t,
          len,
        );
        if (flutter) {
          const amBus = gain(0.75, warm);
          const am = context.createOscillator();
          am.frequency.value = 25 + nextRand() * 5;
          const amDepth = gain(0.25);
          am.connect(amDepth);
          amDepth.connect(amBus.gain);
          am.start(t);
          am.stop(t + len + 0.02);
          envNote(osc, amBus, t, len, 0.048, 0.25);
        } else {
          envNote(osc, warm, t, len, 0.036, 0.28);
        }
      }
    } else {
      // Common Myna / courtyard songbird: melodic two-part chirp + soft breathy noise transient
      const base = 1550 + nextRand() * 950;
      const phrases = 2 + Math.floor(nextRand() * 2);
      let t = startAt;
      for (let i = 0; i < phrases; i++) {
        const len = 0.12 + nextRand() * 0.11;
        const f = base * (0.9 + i * 0.09 + nextRand() * 0.08);
        const osc = context.createOscillator();
        osc.type = 'sine';
        const pts = i % 2 === 0
          ? [f * 0.85, f * 1.16, f * 1.04, f * 0.94]
          : [f * 1.14, f * 0.94, f * 0.84, f * 0.98];
        osc.frequency.setValueCurveAtTime(freqCurve(pts), t, len);
        envNote(osc, voiceBus, t, len, 0.030, 0.2);

        // Soft 2nd harmonic
        const h2 = context.createOscillator();
        h2.type = 'sine';
        h2.frequency.setValueCurveAtTime(freqCurve(pts.map((v) => v * 2)), t, len);
        envNote(h2, voiceBus, t, len, 0.007, 0.2);

        // Tiny breathy syrinx attack puff (natural bird consonant, smoothly rounded so zero click)
        const puff = context.createBufferSource();
        puff.buffer = pinkNoise;
        const puffEnv = gain(0, voiceBus);
        puffEnv.gain.setValueAtTime(0, t);
        puffEnv.gain.linearRampToValueAtTime(0.014, t + 0.014);
        puffEnv.gain.exponentialRampToValueAtTime(0.0005, t + 0.042);
        puffEnv.gain.linearRampToValueAtTime(0, t + 0.055);
        const puffLp = filter('lowpass', 5200, 0.6, puffEnv);
        puff.connect(filter('bandpass', clamp(f * 1.35, 1800, 4200), 2.4, puffLp));
        puff.start(t, nextRand() * (pinkNoise.duration - 0.2), 0.065);

        t += len + 0.10 + nextRand() * 0.14;
      }
    }
  };

  // --- Rare, soft distant South Indian bronze temple bell (inharmonic partials, long fade) ---
  // Calibrated so true peak stays cleanly under -12 dBFS even at max volume (~ -20 to -18 dBFS at default 0.6).
  const bell = (at?: number) => {
    const startAt = nowOf(at) + 0.02;
    const f0 = 368 * (0.996 + nextRand() * 0.008); // ~F#4 cast bronze temple ghanta

    const pan = context.createStereoPanner();
    pan.pan.value = (nextRand() < 0.5 ? -1 : 1) * (0.22 + nextRand() * 0.25);
    pan.connect(master);

    // Distance air filter so the bell sits softly in the temple courtyard
    const distance = filter('lowpass', 3200, 0.55, pan);
    const bellBus = gain(0.062, distance);
    bellBus.connect(echoSend);

    // Cast-bronze inharmonic partial table: [ratio, relAmp, decaySeconds]
    // Twin prime (1.000 / 1.0032) and nominal (2.004 / 2.011) modes produce authentic slow bronze beating.
    const partials: readonly [number, number, number][] = [
      [0.502, 0.28, 9.8],   // Hum (long low bronze sustain)
      [1.000, 0.44, 8.4],   // Prime A
      [1.0032, 0.30, 7.8],  // Prime B (organic ~1.2 Hz cast-bronze beat)
      [1.192, 0.28, 5.9],   // Tierce (characteristic minor-third bell colour)
      [1.498, 0.17, 4.6],   // Quint
      [2.004, 0.24, 3.7],   // Nominal A
      [2.011, 0.15, 3.4],   // Nominal B (~2.6 Hz shimmer)
      [2.756, 0.12, 2.4],   // Superquint (inharmonic bronze overtone)
      [3.310, 0.065, 1.7],  // Upper inharmonic
      [4.185, 0.042, 1.2],  // High bronze shimmer
      [5.404, 0.024, 0.8],  // Brief strike brilliance
    ];

    partials.forEach(([ratio, relAmp, decay], idx) => {
      const osc = context.createOscillator();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(f0 * ratio, startAt);
      const env = gain(0, bellBus);
      // Slight natural mode onset stagger (12-26 ms) avoids artificial phase-locked peak spike
      const onsetDelay = idx * 0.0012;
      const attack = ratio < 1.5 ? 0.022 : 0.012;
      const t0 = startAt + onsetDelay;
      env.gain.setValueAtTime(0, t0);
      env.gain.linearRampToValueAtTime(relAmp, t0 + attack);
      // Smooth exponential bronze fade all the way down to -76 dB, then soft linear ramp to exact 0
      env.gain.exponentialRampToValueAtTime(Math.max(0.00005, relAmp * 0.00016), t0 + decay);
      env.gain.linearRampToValueAtTime(0, t0 + decay + 0.25);
      osc.connect(env);
      osc.start(t0);
      osc.stop(t0 + decay + 0.3);
    });

    // Soft bronze clapper strike transient (warm metallic knock, low-passed so zero broadband click)
    const strike = context.createBufferSource();
    strike.buffer = pinkNoise;
    const strikeEnv = gain(0, bellBus);
    strikeEnv.gain.setValueAtTime(0, startAt);
    strikeEnv.gain.linearRampToValueAtTime(0.09, startAt + 0.009);
    strikeEnv.gain.exponentialRampToValueAtTime(0.0005, startAt + 0.048);
    strikeEnv.gain.linearRampToValueAtTime(0, startAt + 0.065);
    const strikeLp = filter('lowpass', 3000, 0.7, strikeEnv);
    strike.connect(filter('bandpass', f0 * 3.6, 2.0, strikeLp));
    strike.start(startAt, nextRand() * (pinkNoise.duration - 0.2), 0.075);
  };

  // --- Soft footsteps tied to walking speed and floor surface ---
  let footSide = 1;

  const step = (speed = 1.6, surface: FloorSurface = 'stone', at?: number) => {
    const startAt = nowOf(at);
    footSide = -footSide;
    // Smooth speed response: slow stroll (~0.6 m/s) -> 0.0; brisk walk (~4+ m/s) -> 1.0
    const intensity = clamp((speed - 0.5) / 3.5, 0, 1);
    const levelScale = 1.15 + intensity * 1.15;
    const durScale = 1.16 - intensity * 0.34;
    const brightScale = 0.84 + intensity * 0.36;
    const sideTint = footSide > 0 ? 1.03 : 0.97;
    const jitter = 0.94 + nextRand() * 0.12;

    const pan = context.createStereoPanner();
    pan.pan.value = footSide * 0.11;
    pan.connect(master);

    // Band-limit footstep output per floor surface so steps sound soft and organic with zero upper-treble click
    const stepCap = filter('lowpass', surface === 'stone' ? 2800 : surface === 'brick' ? 4200 : 4800, 0.65, pan);

    // Subtle hall echo send on hard surfaces (almost none on soft grass)
    const echoTap = gain(surface === 'grass' ? 0.12 : surface === 'brick' ? 0.55 : 0.9, echoSend);
    pan.connect(echoTap);

    const addBurst = (
      buf: AudioBuffer,
      offset: number,
      dur: number,
      peak: number,
      attack: number,
      filterType: BiquadFilterType,
      freq: number,
      q: number,
    ) => {
      const t = startAt + offset;
      const env = gain(0, stepCap);
      env.gain.setValueAtTime(0, t);
      env.gain.linearRampToValueAtTime(peak, t + attack);
      env.gain.exponentialRampToValueAtTime(Math.max(0.0001, peak * 0.015), t + dur);
      env.gain.linearRampToValueAtTime(0, t + dur + 0.015);
      const src = context.createBufferSource();
      src.buffer = buf;
      src.playbackRate.value = clamp(0.88 + nextRand() * 0.24, 0.7, 1.3);
      src.connect(filter(filterType, clamp(freq, 60, 6000), q, env));
      src.start(t, nextRand() * (buf.duration - 0.5), dur + 0.025);
    };

    if (surface === 'stone') {
      // Bare foot on granite: soft heel pad thud + subtle granite-grain scuff
      const heelDur = 0.075 * durScale;
      const toeDelay = 0.032 * durScale;
      const toeDur = 0.068 * durScale;
      addBurst(brownNoise, 0, heelDur, 0.165 * levelScale, 0.012, 'bandpass', 195 * brightScale * sideTint * jitter, 1.25);
      addBurst(pinkNoise, 0.004, heelDur * 0.9, 0.044 * levelScale, 0.011, 'bandpass', 1050 * brightScale * jitter, 1.15);
      addBurst(pinkNoise, toeDelay, toeDur, 0.056 * levelScale, 0.014, 'bandpass', 760 * brightScale * sideTint, 1.0);
    } else if (surface === 'brick') {
      // Courtyard clay brick: slightly drier, slightly brighter gritty tap
      const heelDur = 0.078 * durScale;
      const toeDelay = 0.034 * durScale;
      const toeDur = 0.075 * durScale;
      addBurst(brownNoise, 0, heelDur, 0.125 * levelScale, 0.012, 'bandpass', 310 * brightScale * sideTint * jitter, 1.0);
      addBurst(pinkNoise, 0.005, heelDur, 0.074 * levelScale, 0.012, 'bandpass', 1850 * brightScale * jitter, 1.05);
      addBurst(pinkNoise, toeDelay, toeDur, 0.058 * levelScale, 0.016, 'bandpass', 2550 * brightScale * sideTint, 1.2);
    } else {
      // Lawn / earth: muffled brush and soft dry grass rustle, minimal hard impact
      const brushDur = 0.12 * durScale;
      addBurst(brownNoise, 0, brushDur * 0.85, 0.062 * levelScale, 0.024, 'lowpass', 240 * brightScale * jitter, 0.7);
      addBurst(pinkNoise, 0.006, brushDur, 0.088 * levelScale, 0.026, 'bandpass', 1050 * brightScale * sideTint, 0.85);
      addBurst(pinkNoise, 0.024 * durScale, brushDur * 0.9, 0.054 * levelScale, 0.024, 'bandpass', 3100 * brightScale * jitter, 1.1);
    }
  };

  let birdIn = 2.5 + nextRand() * 2.5;
  let bellIn = 20 + nextRand() * 14;

  const update = (dt: number, indoor: number, shade: number, at?: number) => {
    const t = nowOf(at);
    setMix(indoor, shade, t);
    if (dt <= 0) return;
    birdIn -= dt;
    if (birdIn <= 0) {
      birdIn = 3.0 + nextRand() * 6.5;
      if (indoor < 0.55) bird(t);
    }
    bellIn -= dt;
    if (bellIn <= 0) {
      bellIn = 48 + nextRand() * 58;
      bell(t);
    }
  };

  return {
    setMix,
    setMaster,
    setAmbienceEnabled,
    update,
    bird,
    bell,
    step,
  };
}

export type SoundEngine = ReturnType<typeof createSoundEngine>;

/**
 * Browser-facing sound controller: lazy-starts on first click, remembers mute & volume in localStorage.
 */
export function createSound(button: HTMLButtonElement, volume: HTMLInputElement) {
  let muted = false;
  let level = 0.6;
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) ?? '{}') as { muted?: boolean; level?: number };
    muted = saved.muted === true;
    if (typeof saved.level === 'number' && Number.isFinite(saved.level)) level = clamp(saved.level, 0, 1);
  } catch {
    // Storage may be blocked; defaults are fine.
  }

  let context: AudioContext | null = null;
  let engine: SoundEngine | null = null;
  let lastIndoor = 0;
  let lastShade = 0;

  const syncUiAndStorage = () => {
    const action = muted ? 'Turn sound on' : 'Mute sound';
    button.classList.toggle('muted', muted);
    button.setAttribute('aria-label', action);
    button.title = action;
    volume.value = String(level);
    if (engine && context) engine.setMaster(level, muted, context.currentTime, 0.08);
    try {
      localStorage.setItem(KEY, JSON.stringify({ muted, level }));
    } catch {
      // Not persisted; still applied.
    }
  };

  const start = () => {
    if (context) return void context.resume();
    context = new AudioContext();
    engine = createSoundEngine(context, {
      initialLevel: 0,
      initialMuted: true,
      initialIndoor: lastIndoor,
      initialShade: lastShade,
    });
    // Smooth fade-in from 0 on first click (or stays at 0 if saved muted)
    engine.setMaster(level, muted, context.currentTime, 0.25);
    syncUiAndStorage();
  };

  button.addEventListener('click', () => {
    muted = !muted;
    start();
    syncUiAndStorage();
  });
  volume.addEventListener('input', (e) => {
    e.stopPropagation();
    level = clamp(Number(volume.value), 0, 1);
    syncUiAndStorage();
  });
  syncUiAndStorage();

  return {
    start,
    /** Call once a frame: indoor and shade are 0 to 1. */
    update(dt: number, indoor: number, shade: number): void {
      lastIndoor = indoor;
      lastShade = shade;
      if (!engine || !context || muted) return;
      engine.update(dt, indoor, shade, context.currentTime);
    },
    /** One soft bare footfall, scaled by walking speed (m/s) and floor type. */
    step(speed = 1.6, surface: FloorSurface = 'stone'): void {
      if (!engine || !context || muted) return;
      engine.step(speed, surface, context.currentTime);
    },
  };
}
