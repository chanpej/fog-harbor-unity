Shader "Fog/Sea" { SubShader { Tags { "Queue"="Geometry+2" } Pass { CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #include "Fog.cginc"
    sampler2D _SandN; struct v2f { float4 pos:SV_POSITION; float3 w:TEXCOORD0; }; v2f vert(float4 p:POSITION){ v2f o; o.w=mul(unity_ObjectToWorld,p).xyz; o.pos=UnityWorldToClipPos(o.w); return o; }
    float4 frag(v2f i):SV_Target { float2 u=i.w.xz; float t=_T; float3 a=tex2D(_SandN,u*.045+float2(t*.012,t*.02)).xyz*2-1, b=tex2D(_SandN,u*.13+float2(-t*.03,t*.014)).xyz*2-1, c=tex2D(_SandN,u*.011+float2(t*.004,-t*.006)).xyz*2-1; float far=length(i.w-_WorldSpaceCameraPos); float3 N=normalize(float3((a.xy*.5+b.xy*.35+c.xy*.8)*lerp(.55,.16,smoothstep(10,90,far)),1)).xzy, V=normalize(_WorldSpaceCameraPos-i.w), R=reflect(-V,N); R.y=abs(R.y);
      float f=.02+.98*pow(1-max(dot(N,V),0),5); float3 o=float3(.004,.010,.012), g=0; for(int k=1;k<=4;k++){ float d=k*k*1.1; g+=max(giAt(i.w+float3(0,1.4,0)+R*d).rgb-.1,0)*exp(-d*.05); } o+=f*(float3(.030,.044,.062)+g*.55); float m=max(dot(R,_MoonDir),0); o+=pow(m,180)*float3(.9,1.15,1.5)*1.6+pow(m,14)*float3(.02,.03,.045); return float4(o,1); }
    ENDCG } } }
