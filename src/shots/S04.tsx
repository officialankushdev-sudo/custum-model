import React from 'react';
import {COLORS, SAFE_CENTER, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {cue} from '../timing';

export const S04: React.FC = () => (
  <Stage bg="white" from={1} to={1.04}>
    <Line y={SAFE_CENTER} size={TYPE.huge} color={COLORS.ink} delay={cue('s4_text')}>
      1984.
    </Line>
  </Stage>
);
