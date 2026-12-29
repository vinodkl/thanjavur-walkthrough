# NEON SOUND (port 5273; scratch .../scratchpad/final/neon-sound/)
Read docs/briefs/final/neon-common.md first. You own the sound code in web/src, and a new small first-visit hint. All sound is made in code; nobody has checked it.
1. Render each sound to WAV offline (same code, OfflineAudioContext in a headless browser), and check with ffmpeg (ebur128, astats, showspectrumpic pictures you look at): no clipping, no click or level jump at loop ends, outside bed about -28 to -24 LUFS, inside quieter, bell rare and soft (peak under -12 dBFS) with a real bronze decay (inharmonic partials, long fade), birds varied and not beeping, footsteps soft and tied to walking speed and floor type.
2. Smooth cross-fade between outside and inside; a gentle hall echo inside. Mute and volume are remembered; nothing plays before the first click.
3. First-visit hint: how to walk, look and start the tour in one short line each, trackpad only, same style as the other panels; goes away on first use and is remembered. Add one line to the credits/about text: what is measured and what is guessed.
4. Typecheck passes; look at screenshots of the hint at 1440 x 900 and 1024 x 700.
Limit for new audio files: none, keep it in code.
