import {Composition, registerRoot} from 'remotion';
import {DURATION_S, FPS} from './content';
import {EditedReel} from './reel';
import '@fontsource-variable/inter';
import '@fontsource/instrument-serif/400-italic.css';
import './style.css';

function Root() {
  return (
    <Composition
      id="EditedReel"
      component={EditedReel}
      durationInFrames={Math.round(DURATION_S * FPS)}
      fps={FPS}
      width={1080}
      height={1920}
    />
  );
}

registerRoot(Root);
