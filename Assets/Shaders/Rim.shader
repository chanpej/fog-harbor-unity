Shader "Fog/Rim" { // 描边：模型沿法线撑大一圈只画背面，线宽按屏幕算，远近一样醒目
  Properties { _Tint("颜色",Vector)=(.85,0,.022,0) _Sway("",Vector)=(0,0,0,0) }
  SubShader { Tags { "Queue"="Geometry+10" } Pass { Cull Front CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #include "UnityCG.cginc"
    #include "Sway.cginc"
    float4 _Tint; float _RimK,_RimS;
    struct v2f { float4 pos:SV_POSITION; float d:TEXCOORD0; };
    v2f vert(float4 p:POSITION,float3 n:NORMAL){ v2f o; p.xyz=sway(p.xyz,n); float3 v=UnityObjectToViewPos(p.xyz), q=normalize(mul((float3x3)UNITY_MATRIX_IT_MV,n)); float2 e=q.xy/max(length(q.xy),.35); o.d=-v.z; o.pos=mul(UNITY_MATRIX_P,float4(v,1)); float4 b=mul(UNITY_MATRIX_P,float4(v-float3(0,0,min(.3,o.d*.08)),1)); o.pos.z=b.z/b.w*o.pos.w; o.pos.xy+=e*float2(UNITY_MATRIX_P[0][0]/abs(UNITY_MATRIX_P[1][1]),sign(UNITY_MATRIX_P[1][1]))*lerp(.0024,.0074,_RimS)*o.pos.w; return o; }
    float4 frag(v2f i):SV_Target { return float4(_Tint.rgb*_RimK*lerp(.3,1,_RimS)*min(exp(i.d*.03),4),1); }
    ENDCG } } }
