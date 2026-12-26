import {AbsoluteFill, Easing, Interactive, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Video, Audio} from '@remotion/media';
import {loadFont} from '@remotion/fonts';
import {Mark} from './Mark';

void loadFont({family:'Manrope',url:staticFile('Manrope.woff2'),weight:'200 800'});
const ease = {extrapolateLeft:'clamp', extrapolateRight:'clamp', easing:Easing.bezier(.32,.02,.22,1)} as const;
const dissolve = {...ease,easing:Easing.inOut(Easing.sin)};

export const Titles = () => {
  const frame=useCurrentFrame();
  return <AbsoluteFill style={{fontFamily:'Manrope',color:'#101214'}}>
    <Interactive.Div name="Engineering" from={610} durationInFrames={204}
      style={{position:'absolute',left:2720,top:414,fontSize:77,fontWeight:420,letterSpacing:-3,color:'#eef0f4',
        opacity:interpolate(frame,[648,690,768,812],[0,1,1,0],dissolve),
        translate:interpolate(frame,[648,702],['0px 55px','0px 0px'],ease)}}>
      Precision in every layer.
    </Interactive.Div>
    <Interactive.Div name="Wordmark" from={1838} durationInFrames={262}
      style={{position:'absolute',left:660,top:922,width:920,
        clipPath:'inset(0 0 '+interpolate(frame,[1838,1918],[100,0],ease)+'% 0)',
        translate:interpolate(frame,[1838,1918],['0px 95px','0px 0px'],ease),
        opacity:interpolate(frame,[1838,1902],[0,1],dissolve)}}>
      <Mark/>
    </Interactive.Div>
    <Interactive.Div name="Sign-off" from={1898} durationInFrames={202}
      style={{position:'absolute',left:580,width:1080,textAlign:'center',top:1160,fontSize:89,fontWeight:430,
        letterSpacing:-3.5,
        translate:interpolate(frame,[1898,1958],['0px 40px','0px 0px'],ease),
        opacity:interpolate(frame,[1898,1950],[0,1],dissolve)}}>
      Sound, refined.
    </Interactive.Div>
  </AbsoluteFill>
};

export const Film = () => {
  const frame=useCurrentFrame();
  return <AbsoluteFill style={{background:'black'}}>
    <Video name="Silhouette and separation" src={staticFile('opening.mp4')} durationInFrames={988} muted
      style={{position:'absolute',inset:0,width:'100%',opacity:interpolate(frame,[0,20],[0,1],{extrapolateRight:'clamp'})}}/>
    <Video name="Return and portrait" src={staticFile('return.mp4')} from={1352} durationInFrames={748} muted
      style={{position:'absolute',inset:0,width:'100%'}}/>
    <Video name="Pressure" src={staticFile('wave.mp4')} from={960} durationInFrames={420} muted
      style={{position:'absolute',inset:0,width:'100%',opacity:interpolate(frame,[960,988,1352,1380],[0,1,1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})}}/>
    <Titles/>
    <Audio name="Score and Foley" src={staticFile('form.wav')}/>
  </AbsoluteFill>
};
