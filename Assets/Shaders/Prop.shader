Shader "Fog/Prop" { // 扫描道具、枯树、玻璃、荒草、人物的靴子和手
  Properties { _Color("颜色",Color)=(1,1,1,1) _MainTex("颜色贴图",2D)="white"{} _Nor("法线",2D)="bump"{} _RM("粗糙金属",2D)="white"{} _Em("自发光图",2D)="white"{} _Emi("自发光",Vector)=(0,0,0,0) _Rough("粗糙",Float)=1 _Metal("金属",Float)=0 _Cut("镂空",Float)=0 _SkyK("反射",Float)=1 _Flags("法线/顶点色/去色/摆动",Vector)=(0,0,0,0) _Probe("取光点",Vector)=(0,0,0,0) _Moon("月光",Float)=1 _Alpha("不透明",Float)=1 [Enum(UnityEngine.Rendering.CullMode)] _Cull("剔除",Float)=2 _Src("",Float)=1 _Dst("",Float)=0 _ZW("",Float)=1 }
  SubShader { Tags { "Queue"="Geometry" } Pass { Cull [_Cull] Blend [_Src] [_Dst] ZWrite [_ZW] CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #pragma multi_compile_instancing
    #include "Fog.cginc"
    sampler2D _MainTex,_Nor,_RM,_Em; float4 _Emi,_Flags,_Probe; float _Rough,_Metal,_Cut,_SkyK,_Moon,_Alpha;
    UNITY_INSTANCING_BUFFER_START(A) UNITY_DEFINE_INSTANCED_PROP(float4,_Color) UNITY_INSTANCING_BUFFER_END(A)
    struct app { float4 p:POSITION; float3 n:NORMAL; float2 uv:TEXCOORD0; float4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
    struct v2f { float4 pos:SV_POSITION; float3 w:TEXCOORD0; float2 uv:TEXCOORD1; float3 n:TEXCOORD2; float3 c:TEXCOORD3; UNITY_VERTEX_INPUT_INSTANCE_ID };
    v2f vert(app v){ v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_TRANSFER_INSTANCE_ID(v,o); float3 w=mul(unity_ObjectToWorld,v.p).xyz; if(_Flags.w>0){ float3 q=mul(unity_ObjectToWorld,float4(0,0,0,1)).xyz; w.x+=sin(_T*1.4+q.x*.6+q.z*.4+v.p.y*3)*.05*(w.y-q.y); } o.w=w; o.pos=UnityWorldToClipPos(w); o.uv=v.uv; o.n=UnityObjectToWorldNormal(v.n); o.c=_Flags.y>0?v.c.rgb:1; return o; }
    float4 frag(v2f i,bool face:SV_IsFrontFace):SV_Target {
      UNITY_SETUP_INSTANCE_ID(i); HAND=_Probe.w; float4 t=tex2D(_MainTex,i.uv), col=UNITY_ACCESS_INSTANCED_PROP(A,_Color); if(_Cut>0) clip(t.a-_Cut); float3 c=t.rgb; if(_Flags.z>0) c=lerp(dot(c,float3(.3,.59,.11)),c,.12)*1.15; float3 rm=tex2D(_RM,i.uv).rgb, Ng=normalize(i.n); if(!face) Ng=-Ng;
      Mtl m; m.c=c*col.rgb*i.c; m.rough=_Rough*rm.g; m.metal=_Metal*rm.b; m.Ng=Ng; m.N=Ng; if(_Flags.x>0){ float3 n=tex2D(_Nor,i.uv).xyz*2-1; m.N=bump(Ng,i.w,i.uv,n); } float sk=_SkyK; if(_SkyK>2&&Ng.y>.9){ float2 q=i.w.xz*7; float rp=length(frac(i.w.xz*.35)-.5); m.N=normalize(float3(sin(q.x+_T*1.7+sin(q.y*1.3))*.05+sin(q.y*2.1-_T*2.3)*.04,1,cos(q.y+_T*1.5+sin(q.x*1.7))*.05+cos(q.x*2.3+_T*1.9)*.04)); m.c=float3(.006,.012,.012); m.rough=.09; sk=.42; } // 水平的玻璃面就是喷泉水面：带细浪，颜色发暗
      float3 Pg=_Probe.w>.5?_Probe.xyz:i.w; return float4(shade(m,i.w,Pg,sk,_Moon)+_Emi.rgb*tex2D(_Em,i.uv).rgb,_Alpha); }
    ENDCG } } }
