Shader "Fog/Shadow" { SubShader { Pass { Cull Off ColorMask 0 Offset 1,1 CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma multi_compile_instancing
    #include "UnityCG.cginc"
    struct app { float4 p:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID }; float4 vert(app v):SV_POSITION { UNITY_SETUP_INSTANCE_ID(v); return UnityObjectToClipPos(v.p); } float4 frag():SV_Target { return 0; }
    ENDCG } } }
