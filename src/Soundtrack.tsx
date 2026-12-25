import React from 'react';
import {Audio, getInputProps, interpolate, Sequence, staticFile} from 'remotion';
import {AUDIO_LEVELS, SFX} from './config';
import {AUDIO, cue, SHOTS} from './timing';

// --props='{"stem":"sfx"}' renders the effects alone (for checking the mix).
const STEM = (getInputProps() as {stem?: string}).stem;

export const Soundtrack: React.FC = () => {
  const silentFrom = SHOTS[10].from; // shot 11: no music, no effects
  const silentTo = SHOTS[11].from; // music returns on shot 12's first word ("So")
  return (
    <>
      {AUDIO.voice && STEM !== 'sfx' ? <Audio src={staticFile('voiceover.mp3')} volume={AUDIO_LEVELS.voice} /> : null}
      {AUDIO.music ? (
        <Audio
          src={staticFile('music.mp3')}
          loop
          volume={(f) => (f >= silentFrom && f < silentTo ? 0 : AUDIO_LEVELS.music)}
        />
      ) : null}
      {SFX.filter((x) => AUDIO.sfx[x.name]).map((x) => {
        const shot = SHOTS[x.shot - 1];
        const local = typeof x.at === 'string' ? cue(x.at) : x.at;
        const len = shot.duration - local;
        // Each effect ends with its shot (hard cut), with a 3-frame fade so
        // tails never click and never leak into the next shot.
        return (
          <Sequence key={x.name} from={shot.from + local} durationInFrames={len}>
            <Audio
              src={staticFile(`sfx/${x.name}.mp3`)}
              volume={(f) => x.vol * interpolate(f, [len - 3, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}
            />
          </Sequence>
        );
      })}
    </>
  );
};
