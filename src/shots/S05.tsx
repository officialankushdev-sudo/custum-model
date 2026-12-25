import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, TYPE} from '../config';
import {Line, Stage, enterStyle, useEnter} from '../primitives';
import {cue} from '../timing';

// A row of ad breaks. On "slot" the middle one lifts and turns dark: bought.
export const S05: React.FC = () => {
  const frame = useCurrentFrame();
  const appear = useEnter(0, 10);
  const lift = interpolate(frame - cue('s5_lift'), [0, 12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE});
  const pw = 120;
  const ph = 320;
  const gap = 44;
  const cy = 800;
  return (
    <Stage bg="white">
      <div style={{position: 'absolute', inset: 0, ...enterStyle(appear)}}>
        {[0, 1, 2, 3, 4].map((i) => {
          const mid = i === 2;
          const x = 540 + (i - 2) * (pw + gap) - pw / 2;
          const k = mid ? lift : 0;
          const shade = Math.round(237 - (237 - 29) * k);
          return (
            <div
              key={i}
              style={{
                position: 'absolute', left: x, top: cy - ph / 2 - 50 * k, width: pw, height: ph, borderRadius: pw / 2,
                background: `rgb(${shade},${shade},${Math.round(240 - (240 - 31) * k)})`,
                boxShadow: `0 ${30 + 40 * k}px ${60 + 60 * k}px rgba(0,0,0,${0.04 + 0.16 * k})`,
              }}
            />
          );
        })}
      </div>
      <Line y={1320} size={TYPE.quiet - 6} color={COLORS.ink} delay={cue('s5_text')}>
        Super Bowl slot.
      </Line>
    </Stage>
  );
};
