import {continueRender, delayRender, staticFile} from 'remotion';

const handle = delayRender('Loading Inter 600');
const face = new FontFace('Inter', `url(${staticFile('fonts/Inter-600.woff2')}) format('woff2')`, {weight: '600'});
face
  .load()
  .then((f) => {
    document.fonts.add(f);
    continueRender(handle);
  })
  .catch((e) => {
    console.error(e);
    continueRender(handle);
  });
