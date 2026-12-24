Shader "Fog/Skin" { // 布、皮革、金属、湿皮共用：顶点色的 alpha 记录质地，超过 1 的颜色自发光；uv1、uv2 存着绑定姿势下的位置和法线
  Properties { _Noise("噪声",2D)="gray"{} _NoiseN("噪声法线",2D)="bump"{} _Fish("湿皮",Float)=0 _Hit("受击",Float)=0 _Life("亮度",Float)=1 _Probe("取光点",Vector)=(0,0,0,0) _Moon("月光",Float)=1 _Alpha("不透明",Float)=1 _Sway("蠕动",Vector)=(0,0,0,0) [Enum(UnityEngine.Rendering.CullMode)] _Cull("剔除",Float)=2 _Src("",Float)=1 _Dst("",Float)=0 _ZW("",Float)=1 }
  SubShader { Tags { "Queue"="Geometry" } Pass { Cull [_Cull] Blend [_Src] [_Dst] ZWrite [_ZW] CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #include "Fog.cginc"
    #include "Sway.cginc"
    sampler2D _Noise,_NoiseN; float _Fish,_Hit,_Life,_Moon,_Alpha; float4 _Probe,_Wound[4];
    struct v2f { float4 pos:SV_POSITION; float3 w:TEXCOORD0; float3 n:TEXCOORD1; float3 o:TEXCOORD2; float3 on:TEXCOORD3; float4 c:TEXCOORD4; };
    v2f vert(float4 p:POSITION,float3 n:NORMAL,float4 c:COLOR,float3 o:TEXCOORD1,float3 on:TEXCOORD2){ v2f v; p.xyz=sway(p.xyz,n); v.w=mul(unity_ObjectToWorld,p).xyz; v.pos=UnityWorldToClipPos(v.w); v.n=UnityObjectToWorldNormal(n); v.o=o; v.on=on; v.c=c; return v; }
    float tri(float3 o,float3 b){ return (tex2D(_Noise,o.zy).g*b.x+tex2D(_Noise,o.xz).g*b.y+tex2D(_Noise,o.xy).g*b.z)*2.2; }
    float4 frag(v2f i,bool face:SV_IsFrontFace):SV_Target {
      HAND=_Probe.w; float3 b=pow(abs(normalize(i.on)),4); b/=b.x+b.y+b.z; float3 o=i.o*lerp(4.2,5.5,_Fish); float g=tri(o,b), big=tri(o*.23,b), sM=i.c.a, mx=max(i.c.r,max(i.c.g,i.c.b)), sG=smoothstep(1.02,1.3,mx), met=smoothstep(.72,.95,sM);
      float3 c=i.c.rgb*lerp(lerp(_Fish>.5?.25:.6,_Fish>.5?1.5:1.25,saturate(g*(_Fish>.5?.62:.5))),1,sG)*lerp(.6,1.25,saturate(big*.5)); c=lerp(c,c*float3(.5,.62,.55),met*smoothstep(1.1,1.5,big)*.8);
      float sB=0; for(int k=0;k<4;k++){ float wd=distance(i.o,_Wound[k].xyz)+(g-1)*.035+(big-1)*.03; sB=max(sB,(1-smoothstep(_Wound[k].w*.35,_Wound[k].w+1e-4,wd))*step(.001,_Wound[k].w)); } c=lerp(c,(_Fish>.5?float3(.06,.10,.02):float3(.12,.006,.008))*(.6+g*.6),sB*.92);
      float3 n1=tex2D(_NoiseN,o.zy).xyz*2-1,n2=tex2D(_NoiseN,o.xz).xyz*2-1,n3=tex2D(_NoiseN,o.xy).xyz*2-1, sT=float3(0,n1.y,n1.x)*b.x+float3(n2.x,0,n2.y)*b.y+float3(n3.xy,0)*b.z; float3 Ng=normalize(i.n); if(!face) Ng=-Ng; float3 dx=ddx(i.w),dy=ddy(i.w);
      Mtl m; m.Ng=Ng; m.N=normalize(Ng+(sT.x*dx/max(length(dx),1e-5)+sT.y*dy/max(length(dy),1e-5))*(_Fish>.5?1.15:.4)*(1-met*.6)*(1-sG)); m.c=c*_Life; m.rough=clamp(lerp(lerp(.96,_Fish>.5?.36:.5,smoothstep(.05,.45,sM)),.34,met)+(g-1)*.14-sB*.45,.12,1); m.metal=met*.92;
      float rim=pow(1-abs(dot(m.N,normalize(_WorldSpaceCameraPos-i.w))),3); float3 e=i.c.rgb*sG*1.3*_Life+(_Fish>.5?float3(.22,.5,.12):float3(.6,.06,.04))*_Hit*(sB*.9+rim*.12)+(_Fish>.5?float3(.02,.05,.045)*rim*_Life:0); return float4(shade(m,i.w,_Probe.w>.5?_Probe.xyz:i.w,1,_Moon)+e,_Alpha); }
    ENDCG } } }
