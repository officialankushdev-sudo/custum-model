import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {Plinth} from '../parts/Plinth';
import {cue} from '../timing';

// The mystery box from shot 1, now on the plinth, lit from above.
export const S06: React.FC = () => {
  const frame = useCurrentFrame();
  const light = interpolate(frame, [0, 14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE});
  const size = 300;
  const topY = 1120;
  return (
    <Stage bg="black">
      <Plinth light={light} topY={topY}>
        <div
          style={{
            position: 'absolute', left: 540 - size / 2, top: topY - size + 6, width: size, height: size, borderRadius: 78,
            background: 'linear-gradient(180deg, #4a4a4e 0%, #232325 30%, #121213 70%, #0a0a0b 100%)',
            boxShadow: '0 30px 60px rgba(0,0,0,0.6)',
          }}
        />
      </Plinth>
      <Line y={470} size={TYPE.quiet} color={COLORS.white} delay={cue('s6_text')}>
        A computer.
      </Line>
    </Stage>
  );
};
