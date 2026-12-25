import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, EASE, TYPE} from '../config';
import {Line, Stage, enterStyle, useEnter} from '../primitives';
import {RIM, RimBox} from '../RimBox';
import {cue, LAST_HOLD_END} from '../timing';

// "for one idea?": a single soft sphere of light. Holds 1 s after the voice,
// then gives way to the rim light from shot 1 so the last frame matches frame 0.
export const S16: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = useEnter(0, 10);
  const fade = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE} as const;
  const out = interpolate(frame, [LAST_HOLD_END, LAST_HOLD_END + 12], [1, 0], fade);
  const rimIn = interpolate(frame, [LAST_HOLD_END + 6, durationInFrames - 4], [0, 1], fade);
  const angle = RIM.startAngle - RIM.degPerFrame * (durationInFrames - frame);
  const d = 230;
  const cy = 800;
  return (
    <AbsoluteFill>
      <Stage bg="black">
        <div style={{position: 'absolute', inset: 0, opacity: out, filter: `blur(${(1 - out) * 12}px)`}}>
          <div style={{position: 'absolute', inset: 0, ...enterStyle(p)}}>
            <div
              style={{
                position: 'absolute', left: 540 - 460, top: cy - 460, width: 920, height: 920, borderRadius: '50%',
                background: 'radial-gradient(closest-side, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0.07) 40%, rgba(255,255,255,0) 100%)',
              }}
            />
            <div
              style={{
                position: 'absolute', left: 540 - d / 2, top: cy - d / 2, width: d, height: d, borderRadius: '50%',
                background: 'radial-gradient(circle at 38% 32%, #ffffff 0%, #f2f2f4 35%, #c9c9ce 75%, #a4a4aa 100%)',
              }}
            />
          </div>
          <Line y={1180} size={TYPE.quiet} color={COLORS.white} delay={cue('s16_text')}>
            One idea?
          </Line>
        </div>
      </Stage>
      {/* outside the drift, so the last frame matches frame 0 of shot 1 */}
      {rimIn > 0 ? <RimBox cx={RIM.cx} cy={RIM.cy} size={RIM.size} angle={angle} opacity={rimIn} /> : null}
    </AbsoluteFill>
  );
};
