// Reads src/words.json (Whisper word timestamps) and writes src/cuts.json:
// shot start frames, in-shot cue frames, total length and which audio files exist.
// Each cut is snapped to the acoustic onset of its word (end of the silence
// before it, from ffmpeg silencedetect) when one is within 0.2 s.
// src/words.json = Whisper small.en + medium.en averaged, with the hand-checked
// corrections in scripts/word_fixes.json.
import {spawnSync} from 'node:child_process';
import {existsSync, readFileSync, writeFileSync} from 'node:fs';

const FPS = 30;
const words = JSON.parse(readFileSync('src/words.json', 'utf8'));
const norm = (w) => w.toLowerCase().replace(/[^a-z0-9']/g, '').replace(/’/g, "'");

// Events in script order. cut = new shot; cue = moment inside a shot.
const EVENTS = [
  ['cut', "apple's"],                                    // 1 rim box
  ['cut', 'only'],                                       // 2 dark screen
  ['cut', 'someone'],                                    // 3 a lie
  ['cut', 'in'], ['cue', '1984', 's4_text'],             // 4 1984
  ['cut', 'they'], ['cue', 'super', 's5_text'], ['cue', 'slot', 's5_lift'], // 5 slots
  ['cut', 'for'], ['cue', 'computer', 's6_text'],        // 6 computer on plinth
  ['cut', 'but'], ['cue', 'never', 's7_text'],           // 7 empty plinth
  ['cut', 'the'], ['cue', 'hated', 's8_text'],           // 8 hated it
  ['cut', 'sell'],                                       // 9 card
  ['cut', 'but'], ['cue', 'sorry', 's10_b1'], ['cue', 'nobody', 's10_b2'], // 10 chat
  ['cut', 'they'],                                       // 11 still
  ['cut', 'so'], ['cue', 'aired', 's12_text'],           // 12 screen on
  ['cut', 'and'], ['cue', 'million', 's13_land'],        // 13 counter
  ['cut', 'in'],                                         // 14 100 days
  ['cut', 'would'], ['cue', 'risk', 's15_text'],         // 15 risk your job?
  ['cut', 'for'], ['cue', 'one', 's16_text'],            // 16 one idea? -> rim returns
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
  if (kind === 'cut' && t > 0 && snap !== undefined) t = snap;
  const f = Math.round(t * FPS);
  if (kind === 'cut') starts.push(f);
  else cues[name] = f - starts[starts.length - 1];
  report.push(`${kind} ${w.padEnd(8)} whisper ${words[i].start.toFixed(2)}s -> ${t.toFixed(2)}s  frame ${f}`);
  i++;
}

// Voice ends where the last silence begins (or at the last word's end).
const lastWordEnd = words[words.length - 1].end;
const voiceEnd = Math.max(lastWordEnd, silStarts.filter((x) => x > lastWordEnd - 0.5).pop() ?? lastWordEnd);
// The last shot holds 1 s after the voice ends, then the rim light returns.
const holdEnd = Math.round((voiceEnd + 1.0) * FPS);
const total = holdEnd + 26;

const audio = {
  voice: existsSync('public/voiceover.mp3'),
  music: existsSync('public/music.mp3'),
  sfx: Object.fromEntries(
    ['rim', 'low-hit', 'tick', 'lift', 'light-on', 'card-land', 'message', 'screen-on', 'counter', 'tip', 'glow']
      .map((n) => [n, existsSync(`public/sfx/${n}.mp3`)]),
  ),
};

writeFileSync('src/cuts.json', JSON.stringify({starts, cues, holdEnd, total, voiceDur, audio}, null, 1));
console.log(report.join('\n'));
console.log({total, seconds: total / FPS, holdEnd, voiceEnd, voiceDur});
console.log('missing:', [!audio.music && 'public/music.mp3', ...Object.entries(audio.sfx).filter(([, v]) => !v).map(([k]) => `public/sfx/${k}.mp3`)].filter(Boolean).join(', '));
