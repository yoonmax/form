import {Composition} from 'remotion';
import {Film, Titles} from './Composition';

export const RemotionRoot = () => (
  <>
    <Composition id="FORM" component={Film} durationInFrames={1050} fps={30} width={3840} height={2160}/>
    <Composition id="Lettering" component={Titles} durationInFrames={1050} fps={30} width={3840} height={2160}/>
  </>
);
