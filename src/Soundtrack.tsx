import React from 'react';
import {Audio, Sequence, staticFile} from 'remotion';
import {AUDIO_LEVELS, SFX} from './config';
import {AUDIO, cue, SHOT17_HOLD_END, SHOTS} from './timing';

export const Soundtrack: React.FC = () => {
  const silentFrom = SHOTS[10].from; // shot 11: no music, no effects
  const silentTo = SHOTS[11].from; // music returns on shot 12's first word ("So")
  return (
    <>
      {AUDIO.voice ? <Audio src={staticFile('voiceover.mp3')} volume={AUDIO_LEVELS.voice} /> : null}
      {AUDIO.music ? (
        <Audio
          src={staticFile('music.mp3')}
          loop
          volume={(f) => (f >= silentFrom && f < silentTo ? 0 : AUDIO_LEVELS.music)}
        />
      ) : null}
      {SFX.filter((x) => AUDIO.sfx[x.name]).map((x) => {
        const local = x.at === 'rim' ? SHOT17_HOLD_END + 6 : typeof x.at === 'string' ? cue(x.at) : x.at;
        return (
          <Sequence key={x.name} from={SHOTS[x.shot - 1].from + local} durationInFrames={SHOTS[x.shot - 1].duration - local}>
            <Audio src={staticFile(`sfx/${x.name}.mp3`)} volume={AUDIO_LEVELS.sfx} />
          </Sequence>
        );
      })}
    </>
  );
};
