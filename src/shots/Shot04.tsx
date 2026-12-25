import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {cue} from '../timing';

// An empty round plinth under a soft spotlight. Nothing arrives.
export const Shot04: React.FC = () => {
  const frame = useCurrentFrame();
  const light = interpolate(frame, [0, 30], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE,
  });
  const cx = 540;
  const topY = 1120; // centre of the plinth's top surface
  const w = 400;
  const h = 280;
  const lip = 76;
  return (
    <Stage bg="black">
      <div style={{position: 'absolute', inset: 0, opacity: light}}>
        {/* the light itself: a soft pool falling around the plinth */}
        <div
          style={{
            position: 'absolute',
            left: cx - 520,
            top: topY - 520,
            width: 1040,
            height: 1040,
            borderRadius: '50%',
            background:
              'radial-gradient(closest-side, rgba(255,255,255,0.11) 0%, rgba(255,255,255,0.05) 45%, rgba(255,255,255,0) 100%)',
          }}
        />
        {/* floor pool */}
        <div
          style={{
            position: 'absolute',
            left: cx - 430,
            top: topY + h - 110,
            width: 860,
            height: 220,
            borderRadius: '50%',
            background: 'radial-gradient(closest-side, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0) 100%)',
          }}
        />
        {/* plinth body */}
        <div
          style={{
            position: 'absolute',
            left: cx - w / 2,
            top: topY,
            width: w,
            height: h,
            borderRadius: `0 0 ${w / 2}px ${w / 2}px / 0 0 ${lip / 2}px ${lip / 2}px`,
            background:
              'linear-gradient(90deg, #070708 0%, #1c1c1e 30%, #29292c 50%, #1c1c1e 70%, #070708 100%)',
          }}
        />
        {/* plinth top, lit from above */}
        <div
          style={{
            position: 'absolute',
            left: cx - w / 2,
            top: topY - lip / 2,
            width: w,
            height: lip,
            borderRadius: '50%',
            background: 'radial-gradient(ellipse at 50% 45%, #7a7a7e 0%, #48484b 55%, #2a2a2c 100%)',
          }}
        />
      </div>
      <Line y={470} size={TYPE.quiet} color={COLORS.white} delay={cue('s4_text')}>
        No computer.
      </Line>
    </Stage>
  );
};
