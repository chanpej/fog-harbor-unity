Shader "Fog/City" { // 整座城共用一个材质：上色、棱角磨损、墙根积灰、雨水流痕，朝上的面潮湿
  SubShader { Tags { "Queue"="Geometry" } Pass { CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #include "Fog.cginc"
    #include "Ssr.cginc"
    UNITY_DECLARE_TEX2DARRAY(_ArrC); UNITY_DECLARE_TEX2DARRAY(_ArrN); UNITY_DECLARE_TEX2DARRAY(_ArrR); sampler2D _Dirt; float4 _Kind[10];
    struct v2f { float4 pos:SV_POSITION; float3 w:TEXCOORD0; float2 uv:TEXCOORD1; float3 n:TEXCOORD2; float3 lo:TEXCOORD3; float3 hi:TEXCOORD4; float3 c:TEXCOORD5; nointerpolation float k:TEXCOORD6; };
    v2f vert(float4 p:POSITION,float3 n:NORMAL,float2 uv:TEXCOORD0,float4 c:COLOR,float4 lo:TEXCOORD1,float4 hi:TEXCOORD2){ v2f o; o.w=p.xyz; o.pos=UnityWorldToClipPos(p.xyz); o.n=n; o.uv=uv; o.lo=lo.xyz; o.hi=hi.xyz; o.c=c.rgb*c.rgb; o.k=floor(c.a*255+.5); return o; }
    float4 frag(v2f i):SV_Target {
      float2 gx=ddx(i.uv),gy=ddy(i.uv); float rel=0; { static const float DEP[10]={.055,.022,.045,.006,.02,.006,.012,.012,.004,.004}; float3 vd=_WorldSpaceCameraPos-i.w; float dist=length(vd), dep=DEP[(int)i.k]*saturate((8-dist)/3);
        if(_Pom>0&&dep>.0015){ float3 N0=normalize(i.n),a=ddx(i.w),b=DY(i.w),bn=cross(b,N0),na=cross(N0,a); float det=dot(a,bn); float2 s=ddx(i.uv),t=DY(i.uv); float3 gu=(bn*s.x+na*t.x)/det,gv=(bn*s.y+na*t.y)/det; float vn=max(dot(vd,N0),.22*dist); float3 D=-(vd-N0*dot(vd,N0))/vn*dep; float2 dir=float2(dot(D,gu),dot(D,gv)); float st=1/_Pom,y=1,hh=1,py=1,ph=1; float2 o=0,po=0;
          [loop] for(int q=0;q<(int)_Pom;q++){ hh=_ArrC.SampleGrad(sampler_ArrC,float3(i.uv+o,i.k),gx,gy).a; if(hh>=y) break; py=y; ph=hh; po=o; y-=st; o=dir*(1-y); } i.uv+=lerp(o,po,saturate((hh-y)/max((hh-y)+(py-ph),1e-4))); rel=(1-hh)*saturate((8-dist)/3)*saturate(dep*40); } }
      float3 u=float3(i.uv,i.k);
      float3 tx=_ArrC.SampleGrad(sampler_ArrC,u,gx,gy).rgb, nm=_ArrN.SampleGrad(sampler_ArrN,u,gx,gy).xyz, rm=_ArrR.SampleGrad(sampler_ArrR,u,gx,gy).rgb; float2 kk=_Kind[(int)i.k].xy; float steel=step(.1,kk.y); float big=tex2D(_Dirt,i.w.xz*.05+i.w.y*.031).g*2.2, fine=tex2D(_Dirt,i.uv*1.7).g*2.2; float3 q=max(min(i.lo,i.hi),0); float e=q.x+q.y+q.z-min(q.x,min(q.y,q.z))-max(q.x,max(q.y,q.z));
      float3 c=tx*i.c*2; float wear=1-smoothstep(.004,.05,e-fine*.018); c=lerp(c,lerp(c*1.3+.02,c*1.6+.03,steel),wear*.7); float3 Ng=normalize(i.n);
      c*=lerp(.66,1.12,saturate(big*.55)); float up=abs(normalize(cross(ddx(i.w),ddy(i.w))).y), leak=smoothstep(.75,1.25,tex2D(_Dirt,float2((i.w.x+i.w.z)*.55,i.w.y*.018)).g*2.2)*(1-up); c*=1-leak*.42; float foot=smoothstep(1.1,0,i.w.y-fine*.3)*(1-up); c=lerp(c,float3(.035,.045,.03)*(.6+fine*.5),foot*.6); float wet=saturate(up*.7+leak*.6+foot*.4)*kk.x; c*=1-wet*.35;
      Mtl m; m.c=c; m.rough=clamp(rm.g*(1-wet*.5)+(big-1)*.12-steel*wear*.15,.16,1); m.metal=rm.b*kk.y; m.Ng=Ng; float2 nn=nm.xy*2-1; m.N=bump(Ng,i.w,i.uv,float3(nn*1.2,sqrt(max(0,1-dot(nn,nn))))); AOK=lerp(1,rm.r,.55)*(1-rel*.35); return float4(shade(m,i.w,i.w,1,1),1); }
    ENDCG } } }
