// 屏幕空间倒影：用上一帧的画面和深度，在世界空间沿反射方向步进
sampler2D _Prev; sampler2D_float _HZ; float4x4 _PVP; float _SsrN,_Pom;
float4 ssr(float3 w,float3 r,float n){
  float g=_SsrN>12?1.27:1.52, t=.12+.12*n, a=t; [loop] for(int k=0;k<(int)_SsrN;k++){
    a=t; t=t*g+.10; float4 c=mul(_PVP,float4(w+r*t,1)); float2 u=c.xy/c.w*.5+.5; if(c.w<.1||any(u<.002)||any(u>.998)) return 0; float d=c.w-tex2Dlod(_HZ,float4(u,0,0)).r;
    if(d>0&&d<(t-a)*1.3+.2){ [unroll] for(int j=0;j<4;j++){ float m=(a+t)*.5; c=mul(_PVP,float4(w+r*m,1)); u=c.xy/c.w*.5+.5; if(c.w>tex2Dlod(_HZ,float4(u,0,0)).r) t=m; else a=m; } float2 e=smoothstep(0,.12,min(u,1-u)); return float4(min(tex2Dlod(_Prev,float4(u,0,0)).rgb,8),e.x*e.y*saturate(1.3-t/26)); } } return 0; }
