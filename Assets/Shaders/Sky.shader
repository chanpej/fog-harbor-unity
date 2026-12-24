Shader "Fog/Sky" { SubShader { Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" } Pass { Cull Off ZWrite Off CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #include "UnityCG.cginc"
    sampler2D _SkyTex; struct v2f { float4 pos:SV_POSITION; float3 d:TEXCOORD0; }; v2f vert(float4 p:POSITION){ v2f o; o.pos=UnityObjectToClipPos(p); o.d=p.xyz; return o; }
    float4 frag(v2f i):SV_Target { float3 d=normalize(i.d); d.xz=-d.xz; float2 u=float2(atan2(d.z,d.x)/6.2831853+.5,asin(clamp(d.y,-1,1))/3.14159265+.5); return float4(min(tex2Dlod(_SkyTex,float4(u,0,0)).rgb,3)*.34+float3(.005,.008,.013),1); }
    ENDCG } } }
