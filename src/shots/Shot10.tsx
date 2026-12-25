import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, EASE, s, SAFE_CENTER, TYPE} from '../config';
import {AbsoluteFill} from 'remotion';
import {Line, Stage} from '../primitives';
import {RIM, RimBox} from '../RimBox';

// "Risk it?" holds, then gives way to the rim light from shot 1, so the
// last frame matches the first frame of the film.
export const Shot10: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const holdEnd = 10 + s(1);
  const fade = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE} as const;
  const textOut = interpolate(frame, [holdEnd, holdEnd + 12], [1, 0], fade);
  const rimIn = interpolate(frame, [holdEnd + 6, durationInFrames - 4], [0, 1], fade);
  const angle = RIM.startAngle - RIM.degPerFrame * (durationInFrames - frame);
  return (
    <AbsoluteFill>
    <Stage bg="black">
      <div style={{position: 'absolute', inset: 0, opacity: textOut, filter: `blur(${(1 - textOut) * 12}px)`}}>
        <Line y={SAFE_CENTER} size={TYPE.big} color={COLORS.white}>
          Risk it?
        </Line>
      </div>
    </Stage>
      {/* outside the drift, so the last frame matches frame 0 of shot 1 */}
      {rimIn > 0 ? <RimBox cx={RIM.cx} cy={RIM.cy} size={RIM.size} angle={angle} opacity={rimIn} /> : null}
    </AbsoluteFill>
  );
};
