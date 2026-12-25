import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, SAFE_CENTER} from '../config';
import {Line, Stage} from '../primitives';
import {cue} from '../timing';

// The only colour in the film. Lands on "million".
export const S13: React.FC = () => {
  const frame = useCurrentFrame();
  const n = Math.round(
    interpolate(frame, [4, cue('s13_land')], [0, 150], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE})
  );
  const [a, b, c] = COLORS.gradient;
  return (
    <Stage bg="white">
      <Line
        y={SAFE_CENTER}
        size={250}
        color={COLORS.ink}
        style={{
          backgroundImage: `linear-gradient(100deg, ${a} 0%, ${b} 52%, ${c} 100%)`,
          WebkitBackgroundClip: 'text', backgroundClip: 'text', WebkitTextFillColor: 'transparent', paddingBottom: 12,
        }}
      >
        ${n}M+
      </Line>
    </Stage>
  );
};
