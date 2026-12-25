import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, SAFE_CENTER} from '../config';
import {Line, Stage} from '../primitives';
import {Screen} from '../parts/Screen';
import {cue} from '../timing';

// The screen from shot 2 finally lights up.
export const S12: React.FC = () => {
  const frame = useCurrentFrame();
  const on = interpolate(frame, [0, 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE});
  return (
    <Stage bg="black">
      <Screen on={on} />
      <Line y={SAFE_CENTER} size={120} color={COLORS.ink} delay={cue('s12_text')}>
        It aired.
      </Line>
    </Stage>
  );
};
