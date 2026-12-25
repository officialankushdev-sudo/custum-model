// Renders one settled still per shot to out/stills/ (3 frames before each cut).
import {execFileSync} from 'node:child_process';
import {readFileSync, rmSync, mkdirSync} from 'node:fs';

const {starts, total, holdEnd} = JSON.parse(readFileSync('src/cuts.json', 'utf8'));
rmSync('out/stills', {recursive: true, force: true});
mkdirSync('out/stills', {recursive: true});
starts.forEach((st, i) => {
  const end = starts[i + 1] ?? total;
  const frame = i === starts.length - 1 ? holdEnd - 2 : end - 3; // last shot: before the rim returns
  const n = String(i + 1).padStart(2, '0');
  execFileSync('npx', ['remotion', 'still', 'Reel', `out/stills/shot${n}.png`, `--frame=${frame}`, '--log=error'], {stdio: 'inherit'});
  console.log('shot', n, 'frame', frame);
});
