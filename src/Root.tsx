import React from 'react';
import {Composition} from 'remotion';
import './font';
import {FPS, HEIGHT, WIDTH} from './config';
import {Reel} from './Reel';
import {TOTAL} from './timing';

export const Root: React.FC = () => (
  <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={FPS} width={WIDTH} height={HEIGHT} />
);
