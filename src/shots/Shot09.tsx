import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, SAFE_CENTER, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {cue} from '../timing';

// The only colour in the film.
export const Shot09: React.FC = () => {
  const frame = useCurrentFrame();
  const n = Math.round(
    interpolate(frame, [2, cue('s9_sub') - 6], [0, 150], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: EASE,
    })
  );
  const [a, b, c] = COLORS.gradient;
  return (
    <Stage bg="white">
      <Line
        y={SAFE_CENTER - 70}
        size={250}
        color={COLORS.ink}
        style={{
          backgroundImage: `linear-gradient(100deg, ${a} 0%, ${b} 52%, ${c} 100%)`,
          WebkitBackgroundClip: 'text',
          backgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          paddingBottom: 12,
        }}
      >
        ${n}M+
      </Line>
      <Line y={SAFE_CENTER + 150} size={75} color={COLORS.grey} delay={cue('s9_sub')}>
        in sales. 100 days.
      </Line>
    </Stage>
  );
};
