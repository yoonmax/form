// FORM | pressure field. Render raw RGB24 to stdout; angles are radians.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <vector>
using namespace std;
constexpr float tau=6.28318530718f;
float sq(float x) {return x*x;}
float mix(float a,float b,float t){return a+(b-a)*t;}
float sat(float v){return min(1.f,max(0.f,v));}
float smooth(float a,float b,float x){
  float t=sat((x-a)/(b-a));
  return sq(t)*(3-2*t);
}
float bell(float x){return 1/sq(1+sq(x));}
unsigned hash32(unsigned x){
  x=(x^(x>>16))*0x7feb352du;
  x=(x^(x>>15))*0x846ca68bu;
  return x^(x>>16);
}
unsigned seed=712976;
float rnd(){return (hash32(++seed)>>8)*(1.f/16777216.f);}
struct Grain {
  float r,x,y,crown,phase,radius,albedo,film,lift;
};
vector<Grain> grains;
void seedGrains(){
  // Pressure medium in radial material coordinates. The rest state describes
  // a central dome, suspension, outer lip and finely turned annular ridges.
  for(int row=0;row<352;row++){
    float r0=(row+.5f)*.00375f;
    float offset=rnd();
    int n=int(tau*r0/.00385f);
    for(int k=0;k<n;k++){
      float r=r0+.00375f*(rnd()-.5f)*.56f;
      float a=tau*(k+offset+.84f*rnd())/n;
      float g=sin(23*a+2.6f*r);
      float rings=.022f+.065f*sq(cos(89*r))+.7f*bell((r-.998f)/.009f)
          +.3f*bell((r-.967f)/.018f)+.52f*bell((r-.845f)/.01f)
          +.28f*bell((r-.748f)/.02f)+.35f*bell((r-.337f)/.014f);
      rings*=mix(1.f,.04f+.96f*smooth(-.15f,.1f,g),smooth(.757f,.767f,r)*smooth(.84f,.83f,r));
      float crown=sqrt(max(0.f,.106f-sq(r)));
      float tilt=.26f*sin(2*a+.55f)+.35f*sq(cos(a-.67f))+.32f;
      rings+=.75f*bell((r-.267f)/.052f)*sq(sat(.47f+.58f*sin(a+.85f)));
      rings*=smooth(1.015f,1.005f,r)*tilt;
      float lift=rnd()>.914f?sq(rnd())*.27f:0;
      float size=.00049f+.00109f*sq(rnd());
      float albedo=.035f+1.5f*sq(sq(rnd()));
      if(rnd()<.012f){albedo*=6;size*=1.33f;}
      grains.push_back({r,cos(a),sin(a),crown,tau*rnd(),size,albedo,rings,lift});
    }
  }
}

struct Light {
  float silver,blue;
  Light operator+(Light b) const {return {silver+b.silver,blue+b.blue};}
  Light operator-(Light b) const {return {silver-b.silver,blue-b.blue};}
  Light operator*(float v) const {return {silver*v,blue*v};}
  void operator+=(Light b){*this=*this+b;}
};
int W,H;
vector<Light> image;
vector<unsigned char> rgb;
// The original bass control signal is sampled at 30 Hz independently of video.
array<float,210> envelope;
float energy(float t){
  float f=max(0.f,min(t*30,208.999f));
  return mix(envelope[int(f)],envelope[int(f)+1],f-int(f));
}
void splat(float x,float y,float blur,float sigma,Light radiance){
  // Convolve a grain with the lens footprint and unit-pixel reconstruction.
  // A soft edge keeps tiny, subpixel highlights stable in motion.
  float r2=sq(blur)+6*sq(sigma)+1.55f;
  float r=sqrt(r2),inv=1/r2;
  if(x+r<0||x-r>=W||y+r<0||y-r>=H)return;
  int endX=min(W,int(x+r)+1),endY=min(H,int(y+r)+1);
  Light peak=radiance*(sq(sigma)*inv*6);
  for(int j=max(0,int(y-r));j<endY;j++){
    float h=1-sq(j-y)*inv;
    for(int i=max(0,int(x-r));i<endX;i++){
      float a=max(0.f,h-sq(i-x)*inv);
      image[j*W+i]+=peak*sq(a);
    }
  }
}
void expose(float t,float exposure){
  float phase=smooth(.14f,2.38f,t)*smooth(6.88f,4.68f,t);
  float sweep=smooth(.01f,3.54f,t)*smooth(6.96f,3.10f,t);
  float lift=smooth(.16f,1.68f,t)*smooth(6.83f,5.25f,t);
  float yaw=.18f*t;
  float pitch=1.27f*phase+.118f*sweep;
  float roll=.18f*sin(t*1.1f)*phase;
  float distance=3.2f-1.42f*phase-.70f*sweep;
  float focal=H*1.36f;
  float centerX=.42f*phase*sin(t*.71f);
  float centerY=.24f*phase*cos(t*.85f);
  float focus=distance+.067f*phase*cos(t*2.15f);
  float iris=.0065f*H;
  float beat=.5f+.5f*cos(2*tau*t-.48f);
  float pulse=.55f*sq(sq(beat))+.45f*energy(t);
  // Leading pressure front leaves the diaphragm, then contracts on the return.
  float frontRadius=1.42f*(min(t,6.96667f-t)-.12f);
  float cy=cos(yaw),sy=sin(yaw),cp=cos(pitch),sp=sin(pitch);
  float cr=cos(roll),sr=sin(roll);
  for(auto &g:grains){
    float r=g.r;
    if(r>1.015f&&lift==0)continue;
    float x=g.x*r,y=g.y*r;
    // Outgoing waves, plus two slower modes reflected across the membrane.
    float p=16*r-3.8f*t+phase*(2*sin(5*x+3*y-.77f*t)+1.4f*cos(3*y+1.85f*t));
    float q=8*x-6*y+2.3f*t+1.5f*sin(5*y-t);
    float h=sin(p),m=cos(q);
    float fine=sin(31*r-7.5f*t+q);
    float wave=.088f*h+.076f*m+.025f*fine+.057f*sin(6*y+1.14f*t);
    float cloud=g.lift*(.63f+.37f*cos(3*t+g.phase));
    float z=(.46f*g.crown+.035f*bell((r-.688f)/.096f))*(1-phase)
      +lift*(wave*(1+.073f*pulse)+cloud+.0018f*cos(g.phase+7*t));
    float front=bell((r-frontRadius)/.075f);
    z+=front*.046f;
    float drift=.026f*front+lift*(.017f*cos(p)+.009f*sin(q)+.42f*cloud);
    x+=g.x*drift;y+=g.y*drift;
    float u=cy*x-sy*y-centerX,v=sy*x+cy*y-centerY;
    float depth=distance+sp*v-cp*z;
    if(depth<.18f)continue;
    float near=smooth(.28f,.73f,depth);
    if(near==0)continue;
    float projected=focal/depth;
    float yCam=cp*v+sp*z;
    float px=.5f*W+projected*(cr*u-sr*yCam);
    float py=.5f*H-projected*(sr*u+cr*yCam);
    if(px<-.04f*W||px>1.04f*W||py<-.08f*H||py>1.08f*H)continue;
    float crest=sq(sat(.46f+.52f*h+.17f*m));
    float rim=sq(sat(.2f+.68f*fine+.4f*m));
    float glint=sq(sq(sat(.49f+.51f*cos(4*t+g.phase+q))));
    float bright=(.013f+crest*(.65f+.46f*glint)+.21f*rim+.07f*glint)
        *smooth(1.30f,.94f,r)*(.56f+.44f*m)*(.68f+.59f*pulse);
    float radiance=mix(g.film*3.1f,bright,lift);
    radiance+=front*(.89f+.52f*pulse)*smooth(1.30f,.94f,r);
    float level=radiance*g.albedo*exposure*near;
    float silver=sat(.29f+.40f*m+.24f*glint+.25f*crest);
    float blur=iris*fabs(1-focus/depth);
    float size=projected*g.radius;
    splat(px,py,blur,size,{level*silver,level*(1-silver)});
  }
}

// Diffusion filter in linear light.
void resolve(){
  int stride=8,w=W/stride,h=H/stride;
  vector<Light> small(w*h),tmp(w*h);
  for(int j=0;j<h*stride;j++)for(int i=0;i<w*stride;i++)
    small[j/stride*w+i/stride]+=image[j*W+i]*(1.f/(stride*stride));
  int k=max(1,H/580);
  for(int pass=0;pass<3;pass++){
    for(int j=0;j<h;j++){
      Light v={};
      for(int i=-k;i<w;i++){
        v+=small[j*w+min(w-1,i+k)];
        if(i>k)v=v-small[j*w+i-k-1];
        if(i>=0)tmp[j*w+i]=v*(1.f/(2*k+1));
      }
    }
    for(int i=0;i<w;i++){
      Light v={};
      for(int j=-k;j<h;j++){
        v+=tmp[min(h-1,j+k)*w+i];
        if(j>k)v=v-tmp[(j-k-1)*w+i];
        if(j>=0)small[j*w+i]=v*(1.f/(2*k+1));
      }
    }
  }
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    int id=j*W+i;
    float x=(i+.5f)/stride-.5f,y=(j+.5f)/stride-.5f;
    int a=clamp(int(x),0,w-2),b=clamp(int(y),0,h-2);
    float fx=sat(x-a),fy=sat(y-b);
    Light haze=(small[b*w+a]*(1-fx)+small[b*w+a+1]*fx)*(1-fy)
      +(small[b*w+w+a]*(1-fx)+small[b*w+w+a+1]*fx)*fy;
    Light color=image[id]+haze*.18f;
    float gain=1.9f*(1-.18f*(sq(2*x/w-1)+sq(2*y/h-1)));
    float dither=float(hash32(id)>>8)/16777216.f;
    auto encode=[&](float a,float floor){
      float z=max(0.f,a*gain);
      return (unsigned char)min(255.f,floor+(255-floor)*sqrt(z/(1+z))+dither);
    };
    rgb[id*3]=encode(color.silver+color.blue*.15f,7);
    rgb[id*3+1]=encode(color.silver*.97f+color.blue*.42f,9);
    rgb[id*3+2]=encode(color.silver*.90f+color.blue,13);
  }
  fwrite(rgb.data(),1,rgb.size(),stdout);
}
int main(int argc,char **argv){
  if(argc!=6){fprintf(stderr,"render WIDTH FIRST END_EXCLUSIVE STEP SAMPLES\n");return 2;}
  W=atoi(argv[1]);H=W*9/16;
  int first=atoi(argv[2]),end=atoi(argv[3]),step=atoi(argv[4]),samples=atoi(argv[5]);
  if(W<128 || W>7680 || W%16 || first<0 || end>420 || end<=first ||
     step<1 || samples<1 || samples>256)return 2;
  ifstream f("../audio/envelope.txt");
  for(int i=0;i<210;i++){
    if(!(f>>envelope[i]))envelope[i]=exp(-.24f*(i%15));
  }
  seedGrains();
  fprintf(stderr,"%zu particles, %d temporal samples, %dx%d\n",grains.size(),samples,W,H);
  image.resize(W*H);rgb.resize(W*H*3);
  for(int n=first;n<end;n+=step){
    fill(image.begin(),image.end(),Light{});
    for(int j=0;j<samples;j++)expose((n+.23f*((j+.5f)/samples-.5f))/60,1.f/samples);
    resolve();fprintf(stderr,"Rendered %d\n",n);
  }
}
