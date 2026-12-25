import React from 'react';
import {COLORS, SAFE_CENTER, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {cue} from '../timing';

export const S08: React.FC = () => (
  <Stage bg="white">
    <Line y={SAFE_CENTER} size={250} color={COLORS.ink} delay={cue('s8_text')}>
      Hated it.
    </Line>
  </Stage>
);
