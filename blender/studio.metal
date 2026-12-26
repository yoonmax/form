#include <metal_stdlib>
using namespace metal;
struct Vertex { float4 position, normal, color, surface; };
struct Fragment {
    float4 clip [[position]];
    float3 pos;
    float3 local;
    float4 normal;
    float4 color;
    float style;
    float depth;
};
vertex Fragment project(uint i [[vertex_id]],device const Vertex *mesh [[buffer(0)]],constant float4 *s [[buffer(1)]]) {
    Vertex v=mesh[i];
    float3 pos=v.position.xyz+s[5+int(v.position.w)].xyz;
    float3 rel=pos-s[0].xyz;
    float z=-dot(rel,s[3].xyz);
    float2 xy=float2(dot(rel,s[1].xyz),dot(rel,s[2].xyz));
    xy+=s[59].xy*(z/s[4].y-1);
    float2 uv=xy*s[0].w+z*(s[59].zw-float2(s[4].x,0));
    return {float4(uv*float2(2.,3.55555556),z-.005,z),pos,v.position.xyz,v.normal,v.color,v.surface.x,z};
}
float hash3(float3 p) {
    p=fract(p*float3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float noise3(float3 p) {
    float3 a=floor(p),u=fract(p);u*=u*(3.-2.*u);
    float2 m=float2(0,1);
    return mix(mix(mix(hash3(a),hash3(a+m.yxx),u.x),mix(hash3(a+m.xyx),hash3(a+m.yyx),u.x),u.y),
               mix(mix(hash3(a+m.xxy),hash3(a+m.yxy),u.x),mix(hash3(a+m.xyy),hash3(a+1),u.x),u.y),u.z);
}
fragment half4 surface(Fragment f [[stage_in]],constant float4 *s [[buffer(1)]]) {
    float3 v=normalize(s[0].xyz-f.pos);
    float3 n=normalize(f.normal.xyz);
    if(dot(n,v)<0)n=-n;
    float metal=f.normal.w, rough=f.color.w;
    float3 col=f.color.xyz;
    float textile=0;
    float factor=saturate(s[21].w/290.);
    if(f.style==1){
        float p=noise3(f.local*565)-.5;
        n=normalize(n+float3(p,noise3(f.local.zxy*564)-.5,noise3(f.local.yxz*567)-.5)*.24);
        col*=.83+.8*p;
        textile=1;
    }
    if(f.style==3){
        float grain=noise3(f.local*float3(1450,64,1590))-.5;
        rough+=grain*.047;
        col*=1+grain*.14;
        n=normalize(n+float3(0,0,grain*.019));
    }
    float3 r=reflect(-v,n);
    float nv=saturate(dot(n,v));
    float3 F=mix(mix(.027,col,metal),float3(1),pow(1-nv,5.));
    float3 diffuse=col*(1-metal)*(1.-F);
    float3 light=(diffuse*.26+F*(.037+.036*(1+n.z)))*factor;
    for(int i=21;i<56;i+=5) {
        float3 delta=s[i].xyz-f.pos;
        float3 l=normalize(delta);
        float nl=saturate(dot(n,l));
        float w=s[i+1].w, h=s[i+2].w;
        float3 illuminant=s[i+4].xyz*s[i].w;
        float falloff=1./(dot(delta,delta)+w*h);
        float3 irradiance=illuminant*falloff*.074;
        light+=irradiance*(diffuse*nl+textile*.043*pow(1-nv,3.)*saturate(.6+dot(l,n)));
        // Convolve the reflected softbox footprint with the microfacet lobe.
        float3 normal=s[i+3].xyz;
        float cosRay=dot(r,normal);
        if(cosRay>0.001){
            float len=dot(delta,normal)/cosRay;
            float3 hit=len*r-delta;
            float2 d=abs(float2(dot(hit,s[i+1].xyz),dot(hit,s[i+2].xyz)));
            float2 hw=float2(w,h);
            float blur=max(.004,rough*rough*len*1.72);
            float2 dist=max(float2(0.),d-hw*.7)/(blur+hw*.3);
            float response=exp(-dot(dist,dist)*.92)*w*h/((w+.38*blur)*(h+.38*blur));
            light+=F*illuminant*(.026/(w*h))*response*saturate(nv*5+.08);
        }
        float nh=saturate(dot(normalize(l+v),n));
        light+=F*irradiance*pow(nh,3./(rough*rough+.005))*.44;
    }
    if(f.style==2)light=col*2*factor;
    return half4(half3(light),half(f.depth));
}
kernel void resolve(texture2d<half,access::read> src [[texture(0)]],texture2d<half,access::read_write> sum [[texture(1)]],constant float4 *s [[buffer(0)]],uint2 p [[thread_position_in_grid]]) {
    float2 size=float2(src.get_width(),src.get_height());
    if(any(float2(p)>=size))return;
    float2 uv=float2(p)/size;
    float4 surface=float4(src.read(p));
    float3 c=surface.rgb;
    if(surface.w==0){
        float g=pow(saturate(1.-length(uv-float2(.605,.55))),2.);
        c=mix(s[56].xyz,s[57].xyz,g);
    }else{
        float ao=0;
        float rad=clamp(size.x*s[0].w*.085/surface.w,6.,size.x*.071);
        float t=hash3(float3(float2(p),s[60].x))*6.283;
        float2 dir=float2(cos(t),sin(t));
        for(int i=0;i<14;i++){
            float step=(i+.45)/14.;
            float2 q=float2(p)+dir*(rad*step*step+1.);
            float d=surface.w-float(src.read(uint2(clamp(q,float2(0),size-1.))).w);
            ao+=smoothstep(.001,.002+.06*step*step,d)*(1-smoothstep(.04,.31,d));
            dir=float2(-.73737*dir.x-.67549*dir.y,.67549*dir.x-.73737*dir.y);
        }
        c*=exp(-ao*.145);
    }
    float vignette=1.-.20*dot(uv-.5,uv-.5);
    c=min(c*vignette,float3(6));
    if(s[60].x>0)c+=float3(sum.read(p).xyz);
    sum.write(half4(half3(c),1),p);
}
kernel void finish(texture2d<half,access::read> src [[texture(0)]],device uchar4 *pixels [[buffer(0)]],constant float &count [[buffer(1)]],uint2 p [[thread_position_in_grid]]) {
    if(p.x>=src.get_width()||p.y>=src.get_height())return;
    float3 L=float3(src.read(p).xyz)/count;
    float3 c=L*(2.51*L+.03)/(L*(2.43*L+.59)+.14);
    float noise=hash3(float3(float2(p),13))-.5;
    c=pow(saturate(c),float3(.454545));
    pixels[p.y*src.get_width()+p.x]=uchar4(uchar3(clamp(c*255.+.5+noise*1.3,0.,255.)),255);
}
