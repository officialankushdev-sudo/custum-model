import {FALLBACK_TOTAL_SECONDS, SHOT_SECONDS, s} from './config';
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

const starts: number[] = c.starts ?? SHOT_SECONDS.map(s);
export const TOTAL: number = c.total ?? s(FALLBACK_TOTAL_SECONDS);

export const SHOTS = starts.map((from, i) => ({from, duration: (starts[i + 1] ?? TOTAL) - from}));

// In-shot cue frames (relative to the shot's first frame), with fallbacks.
const CUE_DEFAULTS: Record<string, number> = {
  s4_text: 3, s5_text: 13, s5_lift: 26, s6_text: 11, s7_text: 3, s8_text: 11, s10_b1: 40, s10_b2: 61,
  s12_text: 16, s13_land: 60, s15_text: 22, s16_text: 16,
};
export const cue = (name: string) => c.cues?.[name] ?? CUE_DEFAULTS[name];

// Frame inside the last shot where "Risk it?" stops holding and the rim returns.
const last = starts.length - 1;
export const SHOT17_HOLD_END = c.holdEnd !== undefined ? c.holdEnd - starts[last] : 39;

export const AUDIO = c.audio ?? {voice: true, music: false, sfx: {}};
