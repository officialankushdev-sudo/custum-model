import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, SAFE_CENTER, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {cue} from '../timing';

// A plain rounded screen lights up white with a wide soft glow.
export const Shot08: React.FC = () => {
  const frame = useCurrentFrame();
  const on = interpolate(frame, [0, 10], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE,
  });
  const w = 720;
  const h = 540;
  const g = Math.round(26 + (255 - 26) * on);
  return (
    <Stage bg="black">
      <div
        style={{
          position: 'absolute',
          left: 540 - 760,
          top: SAFE_CENTER - 760,
          width: 1520,
          height: 1520,
          borderRadius: '50%',
          opacity: on,
          background: 'radial-gradient(closest-side, rgba(255,255,255,0.34) 0%, rgba(255,255,255,0.12) 38%, rgba(255,255,255,0.03) 70%, rgba(255,255,255,0) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 540 - w / 2,
          top: SAFE_CENTER - h / 2,
          width: w,
          height: h,
          borderRadius: 80,
          background: `rgb(${g},${g},${g})`,
          boxShadow: `0 0 40px rgba(255,255,255,${0.35 * on})`,
        }}
      />
      <Line y={SAFE_CENTER} size={120} color={COLORS.ink} delay={cue('s8_text')}>
        It aired.
      </Line>
    </Stage>
  );
};
