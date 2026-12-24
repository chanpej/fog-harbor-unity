// 全部材质共用：烘焙光照体、月光与静态阴影、几盏动态灯。不使用 Unity 自带的灯光
#include "UnityCG.cginc"
#define PI_ 3.14159265
#define DY(a_) (ddy(a_)*_ProjectionParams.x)
sampler3D _Gi; float3 _MoonDir,_MoonCol,_SkA,_SkB,_SkG; float4 _LPos[6],_LCol[6]; int _LNum; float4x4 _ShadowMat; UNITY_DECLARE_SHADOWMAP(_ShadowTex); float _T;
float4 giAt(float3 p){ p.z=-p.z; float4 g=tex3Dlod(_Gi,float4((p+float3(120,0,120))/float3(240,20,240),0)); return float4(g.rgb*g.rgb*8,g.a); }
float moonShadow(float3 P,float3 N){ float4 c=mul(_ShadowMat,float4(P+N*.07,1)); float2 u=c.xy*.5+.5; if(any(u<0)||any(u>1)) return 1; float z=c.z, s=0;
#if defined(UNITY_REVERSED_Z)
  z+=.0008;
#else
  z-=.0008;
#endif
  const float t=1./4096.; s+=UNITY_SAMPLE_SHADOW(_ShadowTex,float3(u+float2(-.7,-.4)*t,z)); s+=UNITY_SAMPLE_SHADOW(_ShadowTex,float3(u+float2(.8,-.6)*t,z)); s+=UNITY_SAMPLE_SHADOW(_ShadowTex,float3(u+float2(-.5,.9)*t,z)); s+=UNITY_SAMPLE_SHADOW(_ShadowTex,float3(u+float2(.6,.7)*t,z)); return s*.25; }
float moon1(float3 P){ float4 c=mul(_ShadowMat,float4(P,1)); float2 u=c.xy*.5+.5; if(any(u<0)||any(u>1)) return 1; return UNITY_SAMPLE_SHADOW(_ShadowTex,float3(u,c.z)); }
float ign(float2 p,float f){ p+=f*5.588238; return frac(52.9829189*frac(dot(p,float2(.06711056,.00583715)))); } float _Frame;
float3 _FireP,_FireC; static float HAND=0, AOK=1; // 第一人称双手只受自己那盏小灯影响
struct Mtl { float3 c; float rough,metal; float3 N,Ng; };
float3 ggx(float3 L,float3 V,float3 N,float3 f0,float r){ float a=r*r; float3 H=normalize(L+V); float nl=saturate(dot(N,L)),nv=saturate(dot(N,V)),nh=saturate(dot(N,H)),vh=saturate(dot(V,H)); float3 F=f0+(1-f0)*exp2((-5.55473*vh-6.98316)*vh); float a2=a*a, v=.5/max(nl*sqrt(a2+(1-a2)*nv*nv)+nv*sqrt(a2+(1-a2)*nl*nl),1e-6), d=nh*nh*(a2-1)+1; return F*(v*a2/(PI_*d*d)); }
float3 one(float3 L,float3 E,float3 V,Mtl m,float3 dif,float3 f0,float r){ float nl=saturate(dot(m.N,L)); return nl*E*(dif/PI_+min(ggx(L,V,m.N,f0,r),HAND>.5?1.5:60)); }
// Pg 是取环境光的位置：第一人称双手整体使用同一个点
float3 shade(Mtl m,float3 P,float3 Pg,float skyK,float moonK){
  float3 V=normalize(_WorldSpaceCameraPos-P), dif=m.c*(1-m.metal), f0=lerp(.04,m.c,m.metal); float3 dn=max(abs(ddx(m.Ng)),abs(ddy(m.Ng))); float r=min(max(m.rough,.0525)+max(max(dn.x,dn.y),dn.z)*.5,1);
  float3 o=0; if(moonK>0){ float nl=dot(m.N,_MoonDir); if(nl>0) o+=one(_MoonDir,_MoonCol*moonK*(moonK<1.5?moonShadow(P,m.Ng):1),V,m,dif,f0,r); }
  if(HAND>.5){ float3 d=_FireP-P; float l=length(d),k=saturate(1-pow(l/4,4)); o+=one(d/l,_FireC*pow(max(l,.05),-1.4)*k*k,V,m,dif,f0,r); } else for(int i=0;i<_LNum;i++){ float3 d=_LPos[i].xyz-P; float l=length(d), k=saturate(1-pow(l/_LPos[i].w,4)); if(k>0) o+=one(d/l,_LCol[i].rgb*pow(max(l,.05),-_LCol[i].w)*k*k,V,m,dif,f0,r); }
  float4 g=giAt(Pg+m.Ng*.62); float3 gE=g.rgb*1.7+float3(.017,.020,.029); if(HAND>.5) gE=max(gE,float3(.062,.066,.078)); /* 暗处也看得清自己的手和武器 */ o+=AOK*dif/PI_*gE*(.78+.34*dot(m.N,normalize(m.Ng+float3(0,.6,0))));
  float3 R=reflect(-V,m.N); float3 g1=giAt(Pg+m.Ng*.4+R*1.6).rgb, g2=giAt(Pg+m.Ng*.4+R*4.2).rgb; float gV=smoothstep(.02,.55,g.a);
  float3 rad=(lerp(_SkA,_SkB,smoothstep(-.15,.75,R.y))+_SkG*pow(max(dot(R,_MoonDir),0),lerp(28,2,r)))*skyK; if(HAND>.5) gV*=.35+1.1*smoothstep(-.35,.7,R.y); rad=rad*gV*.55+(HAND>.5?.5+.75*smoothstep(-.7,.5,R.y):1)*lerp(g1*.5+g2*.5,gE*.45,saturate(r*1.08));
  float nv=saturate(dot(m.N,V)); float4 q=r*float4(-1,-.0275,-.572,.022)+float4(1,.0425,1.04,-.04); float a4=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y; float2 ab=float2(-1.04,1.04)*a4+q.zw; return o+rad*(f0*ab.x+ab.y)*saturate(pow(nv+AOK,exp2(-16*r-1))-1+AOK); }
/// 用屏幕导数求切线，把法线贴图转到世界坐标
float3 bump(float3 N,float3 P,float2 uv,float3 n){ float3 a=ddx(P),b=DY(P); float2 s=ddx(uv),t=DY(uv); float3 a1=cross(b,N),a0=cross(N,a),T=a1*s.x+a0*t.x,B=a1*s.y+a0*t.y; float d=max(dot(T,T),dot(B,B)),k=d==0?0:rsqrt(d); return normalize(T*k*n.x+B*k*n.y+N*n.z); }
