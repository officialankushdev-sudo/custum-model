import React from 'react';
import {COLORS, TYPE} from '../config';
import {Line, Stage, enterStyle, useEnter} from '../primitives';
import {Screen} from '../parts/Screen';

// The screen, still dark. It lights up in shot 12.
export const S02: React.FC = () => {
  const p = useEnter(0, 10);
  return (
    <Stage bg="white">
      <div style={{position: 'absolute', inset: 0, ...enterStyle(p)}}>
        <Screen on={0} cy={800} onWhite />
      </div>
      <Line y={1320} size={TYPE.quiet - 10} color={COLORS.ink} delay={6}>
        Only aired because…
      </Line>
    </Stage>
  );
};
