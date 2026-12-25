// Masters the rendered mix: two-pass linear loudnorm to -14 LUFS, -1.5 dBTP
// (Instagram's playback level), with a gentle 60 Hz high-pass. Video is copied.
import {spawnSync} from 'node:child_process';
import {renameSync} from 'node:fs';

const src = 'out/reel_raw.mp4';
const dst = 'out/reel.mp4';
const target = 'I=-14:TP=-1.5:LRA=11';
const pass1 = spawnSync('ffmpeg', ['-hide_banner', '-i', src, '-af', `highpass=f=60,loudnorm=${target}:print_format=json`, '-f', 'null', '-'], {encoding: 'utf8'}).stderr;
const m = JSON.parse(pass1.slice(pass1.lastIndexOf('{'), pass1.lastIndexOf('}') + 1));
const af = `highpass=f=60,loudnorm=${target}:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true,aresample=48000`;
const r = spawnSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', src, '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', `${dst}.tmp.mp4`], {stdio: 'inherit'});
if (r.status !== 0) process.exit(1);
renameSync(`${dst}.tmp.mp4`, dst);
console.log(`mastered: input ${m.input_i} LUFS / ${m.input_tp} dBTP -> -14 LUFS`);
