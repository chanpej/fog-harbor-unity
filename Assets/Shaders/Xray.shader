Shader "Fog/Xray" { Properties { _Tint("颜色",Vector)=(1,.3,.2,.2) _Sway("",Vector)=(0,0,0,0) } SubShader { Tags { "Queue"="Transparent+5" } Pass { ZTest Always ZWrite Off Blend SrcAlpha OneMinusSrcAlpha CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #include "UnityCG.cginc"
    #include "Sway.cginc"
    float4 _Tint; float4 vert(float4 p:POSITION,float3 n:NORMAL):SV_POSITION { return UnityObjectToClipPos(sway(p.xyz,n)); } float4 frag():SV_Target { return _Tint; }
    ENDCG } } }
