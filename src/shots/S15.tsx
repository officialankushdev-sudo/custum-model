import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, EASE, TYPE} from '../config';
import {Line, Stage, enterStyle, useEnter} from '../primitives';
import {cue} from '../timing';

// A dark card balanced on its edge, slowly tipping. Your job.
export const S15: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = useEnter(0, 10);
  const tip = interpolate(frame, [0, durationInFrames], [0, -11], {extrapolateRight: 'clamp', easing: EASE});
  const cw = 360;
  const ch = 500;
  const baseY = 1060;
  return (
    <Stage bg="white">
      <div style={{position: 'absolute', inset: 0, ...enterStyle(p)}}>
        {/* contact shadow */}
        <div
          style={{
            position: 'absolute', left: 540 - 300, top: baseY - 40, width: 600, height: 80, borderRadius: '50%',
            background: 'radial-gradient(closest-side, rgba(0,0,0,0.16) 0%, rgba(0,0,0,0) 100%)',
          }}
        />
        <div
          style={{
            position: 'absolute', left: 540 - cw / 2, top: baseY - ch, width: cw, height: ch, borderRadius: 64,
            outline: '1px solid transparent', backfaceVisibility: 'hidden',
            background: 'linear-gradient(160deg, #2a2a2d 0%, #1D1D1F 55%, #141416 100%)',
            boxShadow: '0 50px 110px rgba(0,0,0,0.20)',
            transformOrigin: '50% 100%',
            transform: `rotate(${tip}deg)`,
          }}
        />
      </div>
      <Line y={1330} size={TYPE.quiet} color={COLORS.ink} delay={cue('s15_text')}>
        Your job.
      </Line>
    </Stage>
  );
};
