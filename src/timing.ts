import {SHOT_SECONDS, s} from './config';
// Written by scripts/cuts.mjs from src/words.json. Falls back to config timings.
import cuts from './cuts.json';

type Cuts = {
  starts?: number[];
  cues?: Record<string, number>;
  holdEnd?: number;
  total?: number;
  audio?: {voice: boolean; music: boolean; sfx: Record<string, boolean>};
};
const c = cuts as Cuts;

const fromConfig = SHOT_SECONDS.map(([a]) => s(a));
const starts: number[] = c.starts ?? fromConfig;
export const TOTAL: number = c.total ?? s(SHOT_SECONDS[SHOT_SECONDS.length - 1][1]);

export const SHOTS = starts.map((from, i) => ({from, duration: (starts[i + 1] ?? TOTAL) - from}));

// In-shot cue frames (relative to the shot's first frame), with fallbacks.
const CUE_DEFAULTS: Record<string, number> = {
  s3_text: 6, s4_text: 38, s5_text: 45, s6_bubble: s(0.6), s8_text: 16, s9_sub: 96, s10_text: 8,
};
export const cue = (name: string) => c.cues?.[name] ?? CUE_DEFAULTS[name];

// Frame (inside shot 10) where "Risk it?" stops holding and the rim returns.
export const SHOT10_HOLD_END = c.holdEnd !== undefined ? c.holdEnd - starts[9] : SHOTS[9].duration - 40;

export const AUDIO = c.audio ?? {voice: true, music: false, sfx: {}};
