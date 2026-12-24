Shader "Fog/Hd" { // 高清模型：颜色、法线、遮蔽/粗糙/金属三合一、自发光；角色用的伤口、受击、隐身也在这里
  Properties { _Color("颜色",Vector)=(1,1,1,1) _MainTex("颜色贴图",2D)="white"{} _Nor("法线",2D)="bump"{} _RM("遮蔽粗糙金属",2D)="white"{} _Em("自发光图",2D)="white"{} _Emi("自发光",Vector)=(0,0,0,0) _Rough("粗糙",Float)=1 _Metal("金属",Float)=1 _Bump("凹凸",Float)=1 _Sheen("布料绒光",Float)=0 _Fish("湿皮",Float)=0 _Cut("镂空",Float)=0 _SkyK("反射",Float)=1 _Hit("受击",Float)=0 _Life("亮度",Float)=1 _Probe("取光点",Vector)=(0,0,0,0) _Moon("月光",Float)=1 _Alpha("不透明",Float)=1 _Flags("占位",Vector)=(0,0,0,0) _Sway("蠕动",Vector)=(0,0,0,0) _Far("淡出距离",Float)=0 [Enum(UnityEngine.Rendering.CullMode)] _Cull("剔除",Float)=2 _Src("",Float)=1 _Dst("",Float)=0 _ZW("",Float)=1 }
  SubShader { Tags { "Queue"="Geometry" } Pass { Cull [_Cull] Blend [_Src] [_Dst] ZWrite [_ZW] CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #pragma multi_compile_instancing
    #include "Fog.cginc"
    #include "Sway.cginc"
    sampler2D _MainTex,_Nor,_RM,_Em; float4 _Color,_Emi,_Probe,_Wound[4]; float _Far,_Rough,_Metal,_Bump,_Sheen,_Fish,_Cut,_SkyK,_Hit,_Life,_Moon,_Alpha;
    struct app { float4 p:POSITION; float3 n:NORMAL; float4 t:TANGENT; float2 uv:TEXCOORD0; float3 o:TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
    struct v2f { float4 pos:SV_POSITION; float3 w:TEXCOORD0; float2 uv:TEXCOORD1; float3 n:TEXCOORD2; float4 t:TEXCOORD3; float3 o:TEXCOORD4; };
    v2f vert(app v){ v2f o; UNITY_SETUP_INSTANCE_ID(v); v.p.xyz=sway(v.p.xyz,v.n); o.w=mul(unity_ObjectToWorld,v.p).xyz; o.pos=UnityWorldToClipPos(o.w); o.uv=v.uv; o.n=UnityObjectToWorldNormal(v.n); o.t=float4(UnityObjectToWorldDir(v.t.xyz),v.t.w*unity_WorldTransformParams.w); o.o=v.o; return o; }
    float4 frag(v2f i,bool face:SV_IsFrontFace):SV_Target {
      if(_Far>0) clip((_Far*.97-distance(i.w.xz,_WorldSpaceCameraPos.xz))/(_Far*.16)-ign(i.pos.xy,_Frame)); // 走远时逐渐溶解，抗锯齿会把网点抹匀
      HAND=_Probe.w; float4 t=tex2D(_MainTex,i.uv); if(_Cut>0) clip(t.a-_Cut); float3 c=t.rgb*_Color.rgb, rm=tex2D(_RM,i.uv).rgb, Ng=normalize(i.n); if(!face) Ng=-Ng; float3 T=normalize(i.t.xyz-Ng*dot(i.t.xyz,Ng)), B=cross(Ng,T)*i.t.w; if(!face) B=-B; float2 nn=(tex2D(_Nor,i.uv).xy*2-1)*_Bump;
      float sB=0; if(_Hit>0||_Wound[0].y>-8||_Wound[1].y>-8){ for(int k=0;k<4;k++){ float wd=distance(i.o,_Wound[k].xyz)+(t.g-.3)*.05; sB=max(sB,(1-smoothstep(_Wound[k].w*.35,_Wound[k].w+1e-4,wd))*step(.001,_Wound[k].w)); } c=lerp(c,(_Fish>.5?float3(.06,.10,.02):float3(.12,.006,.008))*(.6+rm.r*.6),sB*.85); }
      Mtl m; m.c=c*_Life; m.rough=clamp(_Rough*rm.g-sB*.4,.08,1); m.metal=_Metal*rm.b*(1-sB); m.Ng=Ng; m.N=normalize(T*nn.x+B*nn.y+Ng*sqrt(max(.01,1-saturate(dot(nn,nn))))); AOK=rm.r; float3 V=normalize(_WorldSpaceCameraPos-i.w), Pg=_Probe.w>.5?_Probe.xyz:i.w; float nv=saturate(dot(m.N,V)), e3=pow(1-nv,3);
      float3 o=shade(m,i.w,Pg,_SkyK,_Moon); o+=_Sheen*e3*(giAt(Pg+Ng*.6).rgb*.35+.004)*(c*.7+.06)*rm.r; o+=(_Emi.rgb*tex2D(_Em,i.uv).rgb)*_Life; o+=(_Fish>.5?float3(.22,.5,.12):float3(.6,.06,.04))*_Hit*(sB*.9+e3*.12); if(_Fish>.5) o+=float3(.009,.022,.020)*e3*_Life; return float4(o,_Alpha); }
    ENDCG } } }
