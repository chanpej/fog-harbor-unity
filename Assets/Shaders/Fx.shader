Shader "Fog/Fx" { // 特效层：在雾气合成之后绘制。_Mode 选择画法
  Properties { _Mode("画法",Float)=0 _Tint("颜色",Vector)=(1,1,1,1) _K("强度",Float)=1 _P("参数",Vector)=(0,0,0,0) _MainTex("贴图",2D)="white"{} _Src("",Float)=1 _Dst("",Float)=1 _Z("",Float)=0 }
  SubShader { Tags { "Queue"="Transparent" } Pass { Cull Off ZWrite [_Z] Blend [_Src] [_Dst] CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #include "UnityCG.cginc"
    float _Mode,_K,_T; float4 _Tint,_P; sampler2D _MainTex;
    struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float4 c:COLOR; float3 l:TEXCOORD1; float f:TEXCOORD2; float3 n:TEXCOORD3; float3 v:TEXCOORD4; };
    v2f vert(float4 p:POSITION,float3 n:NORMAL,float2 uv:TEXCOORD0,float4 c:COLOR,float2 s:TEXCOORD1){ v2f o; o.uv=uv; o.c=c; o.l=p.xyz; o.n=UnityObjectToWorldNormal(n);
      if(_Mode<1){ float3 v=mul(UNITY_MATRIX_V,float4(p.xyz,1)).xyz; if(s.y>0){ o.c.rgb*=(.9+.1*sin(_T*9+p.x*7)*sin(_T*5.3-p.z*3))*exp(-length(v)*.018); v.z+=s.y; } o.c.a*=s.y<0?smoothstep(3,12,-v.z):1; v.xy+=(uv-.5)*s.x*1.8/abs(UNITY_MATRIX_P._m11); o.pos=mul(UNITY_MATRIX_P,float4(v,1)); o.v=0; o.f=s.y; } else { float3 w=mul(unity_ObjectToWorld,p).xyz; o.pos=UnityWorldToClipPos(w); o.v=normalize(w-_WorldSpaceCameraPos); o.f=abs(dot(o.n,o.v)); } return o; }
    float gear(float2 p,float r,float n,float a){ float l=length(p), th=atan2(p.y,p.x)+a, e=r*(1+.09*smoothstep(-.35,.35,sin(th*n))); return smoothstep(.02,0,abs(l-e))+smoothstep(.02,0,abs(l-r*.3))*.8+smoothstep(.022,0,abs(sin(th*2.5))*l)*step(r*.3,l)*step(l,r*.93)*.45+smoothstep(e,e-.02,l)*.1; }
    float4 frag(v2f i):SV_Target { float3 c=_Tint.rgb; float t=_T;
      if(_Mode<1){ float a=tex2D(_MainTex,i.uv).a; if(i.f>0) a=a*a*.55+a*.07; return _P.x>0?float4(i.c.rgb,i.c.a*a):float4(i.c.rgb*a,1); }                         // 0 粒子
      if(_Mode<2){ float a=(1-i.uv.y)*(1-i.uv.y), e=smoothstep(.02,.85,i.f), q=i.uv.x*6.2831853, n=.62+.38*sin(q*3+i.uv.y*5-t*2.6)*sin(q*5-i.uv.y*9+t*1.7); return float4(c*a*e*n*_K*1.25,1); }                                                             // 1 向上渐隐的光柱
      if(_Mode<3){ return float4(c*(pow(1-saturate(i.f),2.6)*1.2+.03)*_K*_K,1); }                                                        // 2 冲击波球壳
      if(_Mode<4){ float f=saturate(i.f); return float4(lerp(c*3.2+.6,lerp(c*4,float3(.01,0,.03),smoothstep(.35,.75,f)),_P.x),1); }      // 3 弹道核心
      if(_Mode<5){ float h=saturate(1+i.l.z/1.5); return float4(c*h*h*1.3,1); }                                                          // 4 弹道拖尾
      if(_Mode<6){ return float4(c*pow(i.uv.x,1.6)*pow(i.uv.y,5)*.2,1); }                                                                // 5 刀光
      if(_Mode<7){ float2 p=i.uv*float2(4.2,2.8); float g=gear(p-float2(2.1,1.35),.95,18,t*.8)+gear(p-float2(.75,.7),.55,12,-t*1.25+.2)+gear(p-float2(3.45,.75),.58,12,-t*1.25)+gear(p-float2(3.3,2.1),.45,10,t*1.4)+gear(p-float2(.85,2.1),.48,10,t*1.4); float2 e=min(i.uv,1-i.uv)*float2(4.2,2.8); float a=.05+g*.5+(1-smoothstep(0,.07,min(e.x,e.y)))*.8+_P.y*1.5; return float4(lerp(float3(1,.2,.1),c,smoothstep(0,.5,_P.x))*1.5,saturate(a*.7)); } // 6 齿轮力场
      if(_Mode<8){ float2 u=i.uv*2-1; float r=length(u),a=atan2(u.y,u.x),s=sin(a*5+r*9-t*3)*.5+.5,e=smoothstep(1,.65,r+s*.18); return float4(lerp(float3(.004,.002,.01),float3(.28,.08,.6),pow(s,6)*smoothstep(.2,.8,r)*.8),e*.86*_K); } // 7 墨池
      if(_Mode<9){ float3 p=normalize(i.l); float d=acos(clamp(p.z,-1,1)),a=atan2(p.y,p.x),vein=pow(abs(sin(a*11+sin(d*13)*1.4)),14)*smoothstep(.55,1.5,d); float3 o=lerp(float3(.62,.58,.42),float3(.5,.04,.05),vein*.8+smoothstep(1,2.4,d)*.6); float ir=smoothstep(.62,.58,d); float3 iris=lerp(float3(1.6,.9,.1),float3(.7,.1,.02),smoothstep(.15,.6,d))*(.6+.6*pow(abs(sin(a*24)),3)); o=lerp(o*.55,iris*1.5,ir); float sl=smoothstep(.02,-.02,abs(p.x)-.10*sqrt(max(0,1-pow(p.y/.5,2)))); o=lerp(o,0,sl*ir); float f=1-saturate(i.f); o+=float3(.35,.1,.7)*f*f; o+=pow(max(dot(reflect(i.v,normalize(i.n)),normalize(float3(.3,.8,-.5))),0),40)*.8; return float4(o,1); } // 8 旧日之眼
      if(_Mode<10){ float h=i.uv.y; return float4(float3(1,.86,.6)*(1-h)*(1-h)*pow(saturate(i.f),1.5)*.16,1); }                           // 9 灯塔光束
      if(_Mode>=12){ // 12 掌中咒火：翻涌的焰丝包着一颗亮核；_P.x 为 1 时是蜡烛焰，下蓝上黄
        float3 p=normalize(i.l), q=p*2.6; q.y-=t*(_P.x>0?2.2:.9); float s=0,a=1; for(int k=0;k<4;k++){ q+=sin(q.zxy*1.7+t*float3(1.1,1.6,.8))*.55; s+=a*abs(sin(q.x)*cos(q.y)+sin(q.y)*cos(q.z)+sin(q.z)*cos(q.x))*.6; q=q*1.9+1.3; a*=.5; } float f=saturate(i.f), w=pow(saturate(1.25-s*.75),2.2);
        if(_P.x>0){ float h=p.y*.5+.5; return float4(lerp(float3(.08,.16,.7),lerp(c*2.6,float3(2.6,1.9,.95),f*f),smoothstep(.05,.4,h))*_K*(.75+.35*w),1); }
        float g=1-f; return float4((c*(.05+w*2.1)*(.35+g*1.5)+lerp(c,1,.5)*pow(w,3)*.55+c*pow(g,3)*1.4)*_K,1); }
      if(_Mode<11) return float4(c*_K,_Tint.a);                                                                                          // 10 纯色
      { float a=saturate(1-length(i.uv*2-1)); return float4(c*_K,_Tint.a*smoothstep(0,.45,a)); } }                                                                                                           // 10 纯色加亮
    ENDCG } } }
