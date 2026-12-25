import React from 'react';
import {useCurrentFrame} from 'remotion';
import {COLORS, TYPE} from '../config';
import {Line, Stage} from '../primitives';
import {RIM, RimBox} from '../RimBox';

export const Shot01: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Stage bg="black">
      <RimBox cx={RIM.cx} cy={RIM.cy} size={RIM.size} angle={RIM.startAngle + RIM.degPerFrame * frame} />
      <Line y={1300} size={TYPE.small} color={COLORS.white} delay={6}>
        Apple’s most famous ad.
      </Line>
    </Stage>
  );
};
