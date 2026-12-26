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
    <Interactive.Div name="Engineering" from={305} durationInFrames={102}
      style={{position:'absolute',left:2660,top:414,fontSize:77,fontWeight:420,letterSpacing:-3,color:'#eef0f4',
        opacity:interpolate(frame,[305,331,384,406],[0,1,1,0],dissolve),
        translate:interpolate(frame,[305,345],['0px 55px','0px 0px'],ease)}}>
      Precision in every layer.
    </Interactive.Div>
    <Interactive.Div name="Wordmark" from={919} durationInFrames={131}
      style={{position:'absolute',left:660,top:922,width:920,
        clipPath:'inset(0 0 '+interpolate(frame,[919,959],[100,0],ease)+'% 0)',
        translate:interpolate(frame,[919,959],['0px 95px','0px 0px'],ease),
        opacity:interpolate(frame,[919,951],[0,1],dissolve)}}>
      <Mark/>
    </Interactive.Div>
    <Interactive.Div name="Sign-off" from={949} durationInFrames={101}
      style={{position:'absolute',left:580,width:1080,textAlign:'center',top:1160,fontSize:89,fontWeight:430,
        letterSpacing:-3.5,
        translate:interpolate(frame,[949,979],['0px 40px','0px 0px'],ease),
        opacity:interpolate(frame,[949,975],[0,1],dissolve)}}>
      Sound, refined.
    </Interactive.Div>
  </AbsoluteFill>
};

export const Film = () => {
  const frame=useCurrentFrame();
  return <AbsoluteFill style={{background:'black'}}>
    <Video name="Silhouette and separation" src={staticFile('opening.mp4')} durationInFrames={494} muted
      style={{position:'absolute',inset:0,width:'100%',opacity:interpolate(frame,[0,10],[0,1],{extrapolateRight:'clamp'})}}/>
    <Video name="Return and portrait" src={staticFile('return.mp4')} from={676} durationInFrames={374} muted
      style={{position:'absolute',inset:0,width:'100%'}}/>
    <Video name="Pressure" src={staticFile('wave.mp4')} from={480} durationInFrames={210} muted
      style={{position:'absolute',inset:0,width:'100%',opacity:interpolate(frame,[480,494,676,690],[0,1,1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})}}/>
    <Titles/>
    <Audio name="Score and Foley" src={staticFile('form.wav')}/>
  </AbsoluteFill>
};
