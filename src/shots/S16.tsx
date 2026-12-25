import React from 'react';
import {COLORS, TYPE} from '../config';
import {Line, Stage, enterStyle, useEnter} from '../primitives';
import {cue} from '../timing';

// One idea: a single soft sphere of light.
export const S16: React.FC = () => {
  const p = useEnter(0, 10);
  const d = 230;
  const cy = 800;
  return (
    <Stage bg="black">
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
        One idea.
      </Line>
    </Stage>
  );
};
