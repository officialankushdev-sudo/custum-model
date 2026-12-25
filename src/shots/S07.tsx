import React from 'react';
import {COLORS, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {Plinth} from '../parts/Plinth';
import {cue} from '../timing';

// Same stage, hard cut on "but": the box is gone. Nothing arrives.
export const S07: React.FC = () => (
  <Stage bg="black">
    <Plinth light={1} />
    <Line y={470} size={TYPE.quiet} color={COLORS.white} delay={cue('s7_text')}>
      No computer.
    </Line>
  </Stage>
);
