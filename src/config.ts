import {Easing} from 'remotion';

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;

export const COLORS = {
  black: '#000000',
  white: '#FFFFFF',
  ink: '#1D1D1F',
  grey: '#6E6E73',
  gradient: ['#FF7A18', '#F0326E', '#7B3FF2'] as const,
};

export const TYPE = {
  family: 'Inter',
  weight: 600,
  tracking: '-0.04em',
  huge: 320, // 250-370
  big: 260,
  quiet: 100, // 75-130
  small: 78,
};

// Safe content band.
export const SAFE = {top: 250, bottom: 1520};
export const SAFE_CENTER = (SAFE.top + SAFE.bottom) / 2; // 885

// Motion
export const EASE = Easing.bezier(0.16, 1, 0.3, 1);
export const ENTER_FRAMES = 9;
export const DRIFT = 0.035; // 3.5% per shot

// Fallback shot starts in seconds (17 shots). The real cuts come from
// src/words.json via scripts/cuts.mjs -> src/cuts.json.
export const SHOT_SECONDS: number[] = [
  0.0, 1.6, 2.77, 4.73, 5.98, 7.2, 8.37, 9.74, 11.22, 12.48, 15.76, 17.58, 18.54, 21.72, 23.88, 24.88, 26.05,
];
export const FALLBACK_TOTAL_SECONDS = 28.2;

export const s = (sec: number) => Math.round(sec * FPS);

export const AUDIO_LEVELS = {voice: 1, music: 0.1, sfx: 0.35};

// At most one soft effect per shot (public/sfx/<name>.mp3). Shot 11 has none.
// `at` is the frame inside the shot, or a cue name from timing.ts.
export const SFX: {shot: number; name: string; at: number | string}[] = [
  {shot: 1, name: 'rim', at: 0},
  {shot: 3, name: 'low-hit', at: 10},
  {shot: 4, name: 'tick', at: 's4_text'},
  {shot: 5, name: 'lift', at: 's5_lift'},
  {shot: 6, name: 'light-on', at: 0},
  {shot: 9, name: 'card-land', at: 14},
  {shot: 10, name: 'message', at: 's10_b1'},
  {shot: 12, name: 'screen-on', at: 0},
  {shot: 13, name: 'counter', at: 4},
  {shot: 15, name: 'tip', at: 0},
  {shot: 16, name: 'glow', at: 0},
  {shot: 17, name: 'rim-return', at: 'rim'},
];
