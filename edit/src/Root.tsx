import {Composition} from 'remotion';
import {Film, Titles} from './Composition';

export const RemotionRoot = () => (
  <>
    <Composition id="FORM" component={Film} durationInFrames={2100} fps={60} width={3840} height={2160}/>
    <Composition id="Lettering" component={Titles} durationInFrames={2100} fps={60} width={3840} height={2160}/>
  </>
);
