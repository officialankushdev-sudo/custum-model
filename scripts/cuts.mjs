// Reads src/words.json (Whisper word timestamps) and writes src/cuts.json:
// shot start frames, in-shot cue frames, total length and which audio files exist.
// Each cut is snapped to the acoustic onset of its word (end of the silence
// before it, from ffmpeg silencedetect) when one is within 0.2 s.
import {spawnSync} from 'node:child_process';
import {existsSync, readFileSync, writeFileSync} from 'node:fs';

const FPS = 30;
const words = JSON.parse(readFileSync('src/words.json', 'utf8'));
const norm = (w) => w.toLowerCase().replace(/[^a-z0-9']/g, '').replace(/’/g, "'");

// Events in script order. cut = new shot; cue = moment inside a shot.
const EVENTS = [
  ['cut', "apple's"], ['cut', 'someone'], ['cut', 'in'], ['cue', '1984', 's3_text'],
  ['cut', 'for'], ['cue', 'never', 's4_text'], ['cut', 'the'], ['cue', 'sell', 's5_text'],
  ['cut', 'but'], ['cue', 'sorry', 's6_bubble'], ['cut', 'they'], ['cut', 'so'],
  ['cue', 'aired', 's8_text'], ['cut', 'and'], ['cue', 'in', 's9_sub'], ['cut', 'would'],
  ['cue', 'risk', 's10_text'],
];

const run = (cmd, args) => {
  const r = spawnSync(cmd, args, {encoding: 'utf8'});
  return `${r.stdout}${r.stderr}`;
};
const log = run('ffmpeg', ['-hide_banner', '-i', 'public/voiceover.mp3', '-af', 'silencedetect=n=-40dB:d=0.15', '-f', 'null', '-']);
const onsets = [...log.matchAll(/silence_end: ([\d.]+)/g)].map((m) => +m[1]);
const silStarts = [...log.matchAll(/silence_start: ([\d.]+)/g)].map((m) => +m[1]);
const voiceDur = +run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'public/voiceover.mp3']).trim();

let i = 0;
const starts = [];
const cues = {};
const report = [];
for (const [kind, w, name] of EVENTS) {
  while (i < words.length && norm(words[i].word) !== w) i++;
  if (i >= words.length) throw new Error(`word not found: ${w}`);
  let t = words[i].start;
  const snap = onsets.find((o) => Math.abs(o - t) <= 0.2);
  if (kind === 'cut' && snap !== undefined && starts.length > 0) t = snap;
  const f = Math.round(t * FPS);
  if (kind === 'cut') starts.push(f);
  else cues[name] = f - starts[starts.length - 1];
  report.push(`${kind} ${w.padEnd(8)} whisper ${words[i].start.toFixed(2)}s -> ${t.toFixed(2)}s  frame ${f}`);
  i++;
}

// Voice ends where the last silence begins (or at the last word's end).
const lastWordEnd = words[words.length - 1].end;
const voiceEnd = Math.max(lastWordEnd, silStarts.filter((x) => x > lastWordEnd - 0.5).pop() ?? lastWordEnd);
const holdEnd = Math.round((voiceEnd + 1.0) * FPS); // hold "Risk it?" 1 s after the last word
const total = holdEnd + 26; // then the rim light returns for the loop

const audio = {
  voice: existsSync('public/voiceover.mp3'),
  music: existsSync('public/music.mp3'),
  sfx: Object.fromEntries(
    ['rim', 'low-hit', 'tick', 'light-on', 'card-land', 'message', 'screen-on', 'counter', 'rim-return']
      .map((n) => [n, existsSync(`public/sfx/${n}.mp3`)]),
  ),
};

writeFileSync('src/cuts.json', JSON.stringify({starts, cues, holdEnd, total, voiceDur, audio}, null, 1));
console.log(report.join('\n'));
console.log({total, seconds: total / FPS, holdEnd, voiceEnd, voiceDur});
console.log('missing:', [!audio.music && 'public/music.mp3', ...Object.entries(audio.sfx).filter(([, v]) => !v).map(([k]) => `public/sfx/${k}.mp3`)].filter(Boolean).join(', '));
