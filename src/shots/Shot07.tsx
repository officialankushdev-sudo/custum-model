import React from 'react';
import {COLORS, SAFE_CENTER, TYPE} from '../config';
import {Line, Stage} from '../primitives';

// Completely still. No camera, no entrance.
export const Shot07: React.FC = () => (
  <Stage bg="black" still>
    <Line y={SAFE_CENTER} size={TYPE.small} color={COLORS.white} noEnter>
      They never tried.
    </Line>
  </Stage>
);
