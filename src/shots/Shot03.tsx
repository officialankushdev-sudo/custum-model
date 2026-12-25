import React from 'react';
import {COLORS, SAFE_CENTER, TYPE} from '../config';
import {Line, Stage} from '../primitives';

export const Shot03: React.FC = () => (
  <Stage bg="white" from={1} to={1.04}>
    <Line y={SAFE_CENTER} size={TYPE.huge} color={COLORS.ink}>
      1984.
    </Line>
  </Stage>
);
