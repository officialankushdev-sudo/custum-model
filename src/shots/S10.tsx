import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, TYPE} from '../config';
import {Line, Stage, enterStyle, useEnter} from '../primitives';
import {cue} from '../timing';

const BUBBLE = '#EDEDF0';
const SHADOW = '0 40px 90px rgba(0,0,0,0.08)';
const text: React.CSSProperties = {
  fontFamily: TYPE.family, fontWeight: TYPE.weight, letterSpacing: TYPE.tracking, fontSize: 84, lineHeight: 1,
  color: COLORS.ink, whiteSpace: 'nowrap',
};

const Dot: React.FC<{i: number}> = ({i}) => {
  const frame = useCurrentFrame();
  const t = (frame + i * 5) % 18;
  const o = interpolate(t, [0, 9, 18], [0.35, 1, 0.35], {easing: EASE});
  return <div style={{width: 28, height: 28, borderRadius: 14, background: COLORS.grey, opacity: o}} />;
};

const Row: React.FC<{y: number; children: React.ReactNode}> = ({y, children}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: y, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center'}}>
    {children}
  </div>
);

// "The agency" types... then replies in two messages, each on its word.
export const S10: React.FC = () => {
  const frame = useCurrentFrame();
  const b1 = cue('s10_b1');
  const b2 = cue('s10_b2');
  const dotsIn = useEnter(4, 8);
  const p1 = useEnter(b1);
  const p2 = useEnter(b2);
  // The first bubble eases up to make room for the second.
  const rise = interpolate(frame - b2, [0, 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE});
  const y1 = 860 - 90 * rise;
  return (
    <Stage bg="white">
      <Line y={600} size={64} color={COLORS.grey}>
        The agency
      </Line>
      {frame < b1 ? (
        <Row y={860}>
          <div style={{...enterStyle(dotsIn), background: BUBBLE, borderRadius: 64, padding: '42px 52px', display: 'flex', gap: 16, boxShadow: SHADOW}}>
            {[0, 1, 2].map((i) => <Dot key={i} i={i} />)}
          </div>
        </Row>
      ) : (
        <Row y={y1}>
          <div style={{...enterStyle(p1), ...text, background: BUBBLE, borderRadius: 64, padding: '46px 64px 52px', boxShadow: SHADOW}}>Sorry,</div>
        </Row>
      )}
      {frame >= b2 ? (
        <Row y={1040}>
          <div style={{...enterStyle(p2), ...text, background: BUBBLE, borderRadius: 64, padding: '46px 64px 52px', boxShadow: SHADOW}}>
            nobody wants it.
          </div>
        </Row>
      ) : null}
    </Stage>
  );
};
