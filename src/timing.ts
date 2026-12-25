import {SHOT_SECONDS, s} from './config';

// Shot boundaries in frames. If src/words.json (Whisper word timestamps)
// exists, scripts/cuts.mjs writes src/cuts.json from it and that wins.
import cuts from './cuts.json';

const fromConfig = SHOT_SECONDS.map(([a]) => s(a));
const starts: number[] = (cuts as {starts?: number[]}).starts ?? fromConfig;
export const TOTAL: number = (cuts as {total?: number}).total ?? s(SHOT_SECONDS[SHOT_SECONDS.length - 1][1]);

export const SHOTS = starts.map((from, i) => ({
  from,
  duration: (starts[i + 1] ?? TOTAL) - from,
}));
