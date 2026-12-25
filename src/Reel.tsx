import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {SHOTS} from './timing';
import {Soundtrack} from './Soundtrack';
import {Shot01} from './shots/Shot01';
import {Shot02} from './shots/Shot02';
import {Shot03} from './shots/Shot03';
import {Shot04} from './shots/Shot04';
import {Shot05} from './shots/Shot05';
import {Shot06} from './shots/Shot06';
import {Shot07} from './shots/Shot07';
import {Shot08} from './shots/Shot08';
import {Shot09} from './shots/Shot09';
import {Shot10} from './shots/Shot10';

const COMPONENTS = [Shot01, Shot02, Shot03, Shot04, Shot05, Shot06, Shot07, Shot08, Shot09, Shot10];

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
