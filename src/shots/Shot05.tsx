import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {cue} from '../timing';

// A dark card drops in with a soft shadow and a 6 degree tilt.
export const Shot05: React.FC = () => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, 16], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE,
  });
  const cw = 440;
  const ch = 560;
  const cy = 760;
  const dropY = (1 - p) * -90;
  return (
    <Stage bg="white">
      <div
        style={{
          position: 'absolute',
          left: 540 - cw / 2,
          top: cy - ch / 2 + dropY,
          width: cw,
          height: ch,
          borderRadius: 68,
          outline: '1px solid transparent',
          backfaceVisibility: 'hidden',
          background: 'linear-gradient(160deg, #2a2a2d 0%, #1D1D1F 55%, #141416 100%)',
          boxShadow: `0 ${60 + 40 * p}px ${140}px rgba(0,0,0,${0.22 * p}), 0 20px 40px rgba(0,0,0,${0.08 * p})`,
          transform: `rotate(${-6 * p}deg) scale(${1.04 - 0.04 * p})`,
          opacity: p,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 18,
          fontFamily: TYPE.family,
          fontWeight: TYPE.weight,
          letterSpacing: TYPE.tracking,
        }}
      >
        <div style={{fontSize: 200, lineHeight: 1, color: COLORS.white}}>60s</div>
        <div style={{fontSize: 60, lineHeight: 1, color: COLORS.grey}}>Ad slot</div>
      </div>
      <Line y={1360} size={TYPE.quiet} color={COLORS.ink} delay={cue('s5_text')}>
        “Sell it.”
      </Line>
    </Stage>
  );
};
