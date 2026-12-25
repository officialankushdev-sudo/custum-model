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

// Shot timings in seconds. Replaced by word timings once
// src/words.json exists (see timing.ts).
export const SHOT_SECONDS: [number, number][] = [
  [0.0, 2.5],
  [2.5, 4.0],
  [4.0, 7.2],
  [7.2, 9.8],
  [9.8, 13.0],
  [13.0, 15.9],
  [15.9, 17.8],
  [17.8, 19.2],
  [19.2, 23.9],
  [23.9, 27.5],
];

export const s = (sec: number) => Math.round(sec * FPS);

export const AUDIO_LEVELS = {voice: 1, music: 0.1, sfx: 0.35};

// At most one soft effect per shot (public/sfx/<name>.mp3). Shot 7 has none.
// `at` is the frame inside the shot, or a cue name from timing.ts.
export const SFX: {shot: number; name: string; at: number | string}[] = [
  {shot: 1, name: 'rim', at: 0},
  {shot: 2, name: 'low-hit', at: 0},
  {shot: 3, name: 'tick', at: 's3_text'},
  {shot: 4, name: 'light-on', at: 0},
  {shot: 5, name: 'card-land', at: 14},
  {shot: 6, name: 'message', at: 's6_bubble'},
  {shot: 8, name: 'screen-on', at: 0},
  {shot: 9, name: 'counter', at: 2},
  {shot: 10, name: 'rim-return', at: 'rim'},
];
