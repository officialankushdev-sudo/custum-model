// Renders one representative still per shot to out/stills/.
import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';

const cfg = readFileSync('src/config.ts', 'utf8');
const cuts = JSON.parse(readFileSync('src/cuts.json', 'utf8'));
const secs = [...cfg.matchAll(/\[(\d+\.\d+), (\d+\.\d+)\]/g)].map((m) => Math.round(+m[1] * 30));
const starts = cuts.starts ?? secs;
// Frame inside each shot where it is fully settled.
const offsets = [50, 30, 60, 60, 60, 50, 20, 30, 100, 25];
starts.forEach((st, i) => {
  const n = String(i + 1).padStart(2, '0');
  execFileSync('npx', ['remotion', 'still', 'Reel', `out/stills/shot${n}.png`, `--frame=${st + offsets[i]}`, '--log=error'], {stdio: 'inherit'});
  console.log('shot', n, 'frame', st + offsets[i]);
});
