import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, DRIFT, EASE, ENTER_FRAMES, TYPE} from './config';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Full-frame background plus one slow camera drift (scale) across the shot. */
export const Stage: React.FC<{
  bg: 'black' | 'white';
  still?: boolean;
  from?: number;
  to?: number;
  children: React.ReactNode;
}> = ({bg, still, from = 1, to = 1 + DRIFT, children}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const scale = still
    ? 1
    : interpolate(frame, [0, durationInFrames], [from, to], clamp);
  return (
    <AbsoluteFill style={{background: COLORS[bg], overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${scale})`, transformOrigin: '50% 46%'}}>
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 0..1 entrance progress with the house ease. */
export const useEnter = (delay = 0, frames = ENTER_FRAMES) => {
  const frame = useCurrentFrame();
  return interpolate(frame - delay, [0, frames], [0, 1], {...clamp, easing: EASE});
};

export const enterStyle = (p: number): React.CSSProperties => ({
  opacity: p,
  filter: `blur(${(1 - p) * 12}px)`,
  transform: `scale(${1.04 - 0.04 * p})`,
});

/** One line of text, centred horizontally, centred on y. */
export const Line: React.FC<{
  y: number;
  size: number;
  color: string;
  delay?: number;
  noEnter?: boolean;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({y, size, color, delay = 0, noEnter, style, children}) => {
  const p = useEnter(delay);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        top: y,
        transform: 'translateY(-50%)',
        display: 'flex',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          fontFamily: TYPE.family,
          fontWeight: TYPE.weight,
          letterSpacing: TYPE.tracking,
          fontSize: size,
          lineHeight: 1,
          color,
          whiteSpace: 'nowrap',
          textAlign: 'center',
          ...(noEnter ? {} : enterStyle(p)),
          ...style,
        }}
      >
        {children}
      </div>
    </div>
  );
};
