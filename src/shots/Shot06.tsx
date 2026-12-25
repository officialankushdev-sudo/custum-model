import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, SAFE_CENTER, TYPE} from '../config';
import {Stage, enterStyle, useEnter} from '../primitives';
import {cue} from '../timing';

const BUBBLE = '#EDEDF0';
// Dots type until the reply's first word ("Sorry").
const DOTS_END = cue('s6_bubble');

const Dot: React.FC<{i: number}> = ({i}) => {
  const frame = useCurrentFrame();
  // A slow breathing pulse, offset per dot.
  const t = (frame + i * 5) % 18;
  const o = interpolate(t, [0, 9, 18], [0.35, 1, 0.35], {easing: EASE});
  return <div style={{width: 30, height: 30, borderRadius: 15, background: COLORS.grey, opacity: o}} />;
};

export const Shot06: React.FC = () => {
  const frame = useCurrentFrame();
  const dotsIn = useEnter(0, 8);
  const bubbleIn = useEnter(DOTS_END);
  const showDots = frame < DOTS_END;
  const bubbleShadow = '0 40px 90px rgba(0,0,0,0.08)';
  return (
    <Stage bg="white">
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: SAFE_CENTER,
          transform: 'translateY(-50%)',
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        {showDots ? (
          <div
            style={{
              ...enterStyle(dotsIn),
              background: BUBBLE,
              borderRadius: 70,
              padding: '46px 56px',
              display: 'flex',
              gap: 18,
              boxShadow: bubbleShadow,
            }}
          >
            {[0, 1, 2].map((i) => (
              <Dot key={i} i={i} />
            ))}
          </div>
        ) : (
          <div
            style={{
              ...enterStyle(bubbleIn),
              background: BUBBLE,
              borderRadius: 70,
              padding: '52px 72px 58px',
              boxShadow: bubbleShadow,
              fontFamily: TYPE.family,
              fontWeight: TYPE.weight,
              letterSpacing: TYPE.tracking,
              fontSize: 88,
              lineHeight: 1,
              color: COLORS.ink,
              whiteSpace: 'nowrap',
            }}
          >
            Nobody wants it.
          </div>
        )}
      </div>
    </Stage>
  );
};
