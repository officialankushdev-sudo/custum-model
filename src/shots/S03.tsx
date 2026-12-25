import React from 'react';
import {COLORS, SAFE_CENTER, TYPE} from '../config';
import {Line, Stage} from '../primitives';

export const S03: React.FC = () => (
  <Stage bg="black">
    <Line y={SAFE_CENTER} size={TYPE.huge} color={COLORS.white} delay={10}>
      A lie.
    </Line>
  </Stage>
);
