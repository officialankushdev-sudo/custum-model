import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {SHOTS} from './timing';
import {Soundtrack} from './Soundtrack';
import {S01} from './shots/S01';
import {S02} from './shots/S02';
import {S03} from './shots/S03';
import {S04} from './shots/S04';
import {S05} from './shots/S05';
import {S06} from './shots/S06';
import {S07} from './shots/S07';
import {S08} from './shots/S08';
import {S09} from './shots/S09';
import {S10} from './shots/S10';
import {S11} from './shots/S11';
import {S12} from './shots/S12';
import {S13} from './shots/S13';
import {S14} from './shots/S14';
import {S15} from './shots/S15';
import {S16} from './shots/S16';
import {S17} from './shots/S17';

const COMPONENTS = [S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13, S14, S15, S16, S17];

export const Reel: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    {COMPONENTS.map((C, i) => (
      <Sequence key={i} from={SHOTS[i].from} durationInFrames={SHOTS[i].duration} name={`Shot ${i + 1}`}>
        <C />
      </Sequence>
    ))}
    <Soundtrack />
  </AbsoluteFill>
);
