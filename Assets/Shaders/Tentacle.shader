Shader "Fog/Tentacle" { // 锥形触手：沿 y 生长，顶点里算弯曲。_A 相位、长度、粗细、前倾；_B 生长、卷曲、速度、边缘光
  Properties { _Color("颜色",Color)=(1,1,1,1) _A("",Vector)=(0,1,1,0) _B("",Vector)=(1,1,1,0) }
  SubShader { Tags { "Queue"="Geometry" } Pass { CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #include "Fog.cginc"
    float4 _Color,_A,_B; struct v2f { float4 pos:SV_POSITION; float3 w:TEXCOORD0; float3 n:TEXCOORD1; float3 c:TEXCOORD2; float3 l:TEXCOORD3; };
    float3 tc(float h){ float t=_T*_B.z+_A.x, k=h*h; return float3(sin(h*3.4+t*1.1)*k*.42+sin(h*7-t*1.7)*k*.1,h*(1-.16*_B.y*k),(cos(h*2.8+t*.8)*.28+_A.w*_B.y)*k)*_A.y*_B.x; }
    v2f vert(float4 p:POSITION,float3 n:NORMAL,float4 c:COLOR){ v2f o; p.xz=-p.xz; n.xz=-n.xz; float h=p.y; float3 d=normalize(tc(min(1,h+.03))-tc(max(0,h-.03))+float3(0,1e-4,0)), x=normalize(cross(d,float3(0,0,1))), z=cross(x,d); float3 q=tc(h)+(x*p.x+z*p.z)*_A.z*lerp(.4,1,_B.x); o.w=mul(unity_ObjectToWorld,float4(q,1)).xyz; o.pos=UnityWorldToClipPos(o.w); o.n=UnityObjectToWorldNormal(x*n.x+z*n.z+d*n.y*.2); o.c=c.rgb; o.l=float3(p.x,h,p.z); return o; }
    sampler2D _Dirt; float n2(float2 u){ return tex2Dlod(_Dirt,float4(u,0,0)).g*2.2; }
    /// 表面高低：内侧两排吸盘，外侧横向褶皱和疙瘩；x 高度 y 吸盘环 z 吸盘底
    float3 relief(float a,float L){ float s=a*2.3, k=saturate(1-abs(a)/1.05); float row=s>0?1:-1; float2 g=float2((abs(s)-.62)/.50,frac(L*1.0+(row>0?.5:0))*2-1); float d=length(g), cup=k>0?1:0, ring=cup*smoothstep(.30,.08,abs(d-.62)), pit=cup*smoothstep(.55,.15,d); float back=smoothstep(.7,1.5,abs(a)); float fold=back*(.5+.5*sin(L*5.5+sin(a*3)*.9+sin(L*1.3)*1.2))*.45, bump=back*smoothstep(.42,.75,n2(float2(a*.35,L*.09)))*.6; return float3(ring*.8-pit*.55+fold+bump,ring,pit); }
    float4 frag(v2f i):SV_Target {
      float a=atan2(i.l.x,i.l.z), rad=_A.z*lerp(.4,1,_B.x)*max(length(i.l.xz),.02), L=i.l.y*_A.y/max(_A.z,.02)*.62; float3 R=relief(a,L); float near=saturate(1-(length(_WorldSpaceCameraPos-i.w)-9)/9);
      float3 Ng=normalize(i.n), dx=ddx(i.w), dy=DY(i.w), r1=cross(dy,Ng), r2=cross(Ng,dx); float det=dot(dx,r1); float bs=_A.z*.30*near; float3 gr=(det<0?-1:1)*(ddx(R.x)*bs*r1+DY(R.x)*bs*r2); float3 N=normalize(abs(det)*Ng-gr);
      float mot=n2(float2(a*.22+.3,L*.045)), sp=smoothstep(.40,.62,n2(float2(a*.6,L*.16)+.37)); float inner=smoothstep(1.25,.75,abs(a)); float3 base=i.c*_Color.rgb; float g0=dot(base,.333); float3 back=lerp(base*.42,float3(g0*.50,g0*.30,g0*.34),saturate(mot*1.3-.15)); back=lerp(back,base*1.15+.01,sp*.45); float3 belly=lerp(float3(.42,.30,.26),float3(.30,.17,.19),saturate(mot))*(.35+g0*1.6); float3 c=lerp(back,belly,inner); c=lerp(c,float3(.50,.36,.31)*(.4+g0),R.y*.55); c*=1-R.z*.62;
      Mtl m; m.c=c; m.rough=lerp(.30,.17,sp*.5+R.y*.4); m.metal=0; m.N=N; m.Ng=Ng; AOK=1-R.z*.6; float nv=abs(dot(N,normalize(_WorldSpaceCameraPos-i.w))), r=pow(1-nv,2.5); float3 o=shade(m,i.w,i.w,1,1); o+=giAt(i.w+Ng*.4).rgb*c*pow(1-nv,2)*.35; return float4(o+float3(.35,.12,.8)*_B.w*r,1); }
    ENDCG } } }
