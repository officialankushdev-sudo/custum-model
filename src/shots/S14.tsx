import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, TYPE} from '../config';
import {Line, Stage, enterStyle, useEnter} from '../primitives';

// 100 days: a quiet bar fills across the shot.
export const S14: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const fill = interpolate(frame, [6, durationInFrames - 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const barIn = useEnter(4);
  const w = 560;
  return (
    <Stage bg="black">
      <Line y={760} size={TYPE.huge + 20} color={COLORS.white}>
        100
      </Line>
      <Line y={1000} size={TYPE.quiet} color={COLORS.grey} delay={3}>
        days.
      </Line>
      <div style={{position: 'absolute', left: 540 - w / 2, top: 1220, width: w, height: 18, borderRadius: 9, background: '#1D1D1F', ...enterStyle(barIn)}}>
        <div style={{width: w * fill, height: 18, borderRadius: 9, background: COLORS.white, boxShadow: '0 0 30px rgba(255,255,255,0.35)'}} />
      </div>
    </Stage>
  );
};
