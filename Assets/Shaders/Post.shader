Shader "Hidden/Fog/Post" { // 体积雾 → 去噪 → 合成 → 泛光 → 色调映射与疯狂扭曲
  Properties { _MainTex("",2D)="black"{} }
  CGINCLUDE
  #include "Fog.cginc"
  sampler2D _MainTex,_MainTex2,_Dep,_FogTex,_FogA,_Bloom,_Dirt; float4 _MainTex_TexelSize,_FogTex_TexelSize,_FogA_TexelSize; float4x4 _IVP; float2 _NF,_Dir; float _Dbg,_Hurt,_Ex,_Mad,_Pun,_Shp,_Shaft,_AoK,_Rst,_Dofk; float4 _Pj; sampler2D_float _HZ; sampler2D _AoTex,_Hist,_Dof; float4 _HZ_TexelSize,_AoTex_TexelSize,_Hist_TexelSize; float4x4 _PVP; int _CapN; float4 _CapA[8],_CapB[8];
  struct v2f { float4 pos:SV_POSITION; float2 u:TEXCOORD0; }; v2f vert(float4 p:POSITION,float2 uv:TEXCOORD0){ v2f o; o.pos=UnityObjectToClipPos(p); o.u=uv; return o; }
  v2f tri(uint i:SV_VertexID){ v2f o; o.u=float2((i<<1)&2,i&2); o.pos=float4(o.u*2-1,0,1);
  #if UNITY_UV_STARTS_AT_TOP
    o.pos.y*=-1;
  #endif
    return o; }
  // 深度缓冲里的值换成裁剪空间的 z：D3D 相同，OpenGL（浏览器）是 -1 到 1
  #if defined(UNITY_REVERSED_Z)
  #define NZ(z_) (z_)
  #else
  #define NZ(z_) ((z_)*2-1)
  #endif
  float raw(float2 u){ return SAMPLE_DEPTH_TEXTURE_LOD(_Dep,float4(u,0,0)); } float ln(float2 u){ return LinearEyeDepth(raw(u)); }
  float4 march(v2f i):SV_Target {
    float z=raw(i.u); float4 p=mul(_IVP,float4(i.u*2-1,NZ(z),1)); float3 cp=_WorldSpaceCameraPos, v=p.xyz/p.w-cp; float far=length(v); float3 r=v/far;
    #if defined(UNITY_REVERSED_Z)
    bool sky=z<=0;
    #else
    bool sky=z>=1;
    #endif
    float L=min(far,sky?95:75), j=ign(i.pos.xy,_Frame), T=1, mu=max(dot(r,_MoonDir),0), ph=.35+.9*pow(mu,3)+5*pow(mu,40), last=0; float3 S=0;
    for(int k=0;k<14;k++){ float q=(k+j)/14, D=L*q*q*.75+L*q*.25, ds=D-last; last=D; float3 w=cp+r*D; float n=tex2Dlod(_Dirt,float4(w.xz*.012+float2(_T*.006,_T*.004)+w.y*.02,0,2)).g*2.2, hg=max(w.y,0), den=(.0095+.030*exp(-hg*.42)*clamp(n*1.5-.6,0,1.8)+.010*exp(-hg*.09))*(w.z<-96?1.5:1); float4 g=giAt(w); den*=lerp(.3,.85,smoothstep(.02,.4,g.a)); float mv=_Shaft>0?.16+.30*g.a+.95*moon1(w):.25+g.a; float3 li=g.rgb/(1+g.rgb*.35)*.42+float3(.010,.0155,.0235)*mv*ph; float a=exp(-den*ds*1.25); S+=T*(1-a)*li; T*=a; }
    if(far>L){ float ex=exp(-(far-L)*.014*exp(-max(cp.y+r.y*far*.5,0)*.02)); S+=T*(1-ex)*float3(.0080,.0125,.0195)*ph; T*=ex; }
    for(int q=0;q<_LNum;q++){ float3 c=_LPos[q].xyz-cp; float b=dot(c,r), h=sqrt(max(dot(c,c)-b*b,.03)); S+=_LCol[q].rgb*((atan((min(far,40)-b)/h)+atan(b/h))/h)*(q==0?.0006:.0022); } return float4(S,T); }   // 灯火照亮周围的雾：沿视线积分 1/d² 有解析解
  // ---------- 半分辨率线性深度、环境光遮蔽、角色影子 ----------
  float4 halfz(v2f i):SV_Target { float2 px=_Pj.zw*.5; int2 c=(int2)i.pos.xy; float a=raw(i.u-px),b=raw(i.u+px); return LinearEyeDepth(((c.x+c.y)&1)?max(a,b):min(a,b)); }
  float hz(float2 u){ return tex2Dlod(_HZ,float4(u,0,0)).r; } float3 vp(float2 u,float z){ return float3((u*2-1)*_Pj.xy*z,z); }
  float4 occ(v2f i):SV_Target {
    float2 u=i.u,px=_HZ_TexelSize.xy; float z=hz(u); if(z>70) return 1; float3 P=vp(u,z), r=vp(u+float2(px.x,0),hz(u+float2(px.x,0)))-P, l=P-vp(u-float2(px.x,0),hz(u-float2(px.x,0))), t=vp(u+float2(0,px.y),hz(u+float2(0,px.y)))-P, d=P-vp(u-float2(0,px.y),hz(u-float2(0,px.y))); float3 X=abs(r.z)<abs(l.z)?r:l, Y=abs(t.z)<abs(d.z)?t:d, N=normalize(cross(Y,X)); if(dot(N,P)>0) N=-N;
    float n=ign(i.pos.xy,_Frame), m=ign(i.pos.yx+17,_Frame), R=lerp(.55,1.5,saturate(z/14)), s=min(R/(z*_Pj.y)*.5,.12), o=0; float2 asp=float2(_Pj.y/_Pj.x,1);
    for(int k=0;k<4;k++){ float a=(k+n)*1.5707963; float2 e=float2(cos(a),sin(a))*asp*s; float h=0; for(int j=0;j<3;j++){ float q=(j+.25+m*.75)/3; float2 c=u+e*q*q; float3 v=vp(c,hz(c))-P; float L=length(v); h=max(h,(dot(v/max(L,1e-4),N)-.12)*saturate(1.15-L*L/(R*R))); } o+=h; } float ao=saturate(1-o*.25*1.5); ao=lerp(pow(ao,1.25),1,saturate((z-35)/35));
    float sh=1; if(_CapN>0){ float3 W=mul(unity_CameraToWorld,float4(P,1)).xyz; for(int c=0;c<_CapN;c++){ float3 F=_CapA[c].xyz; float H=_CapA[c].w,rd=H*.15; float3 q=W-F; if(dot(q,q)>40||W.y>F.y+H*1.2) continue; float3 A=F+float3(0,rd,0), L=_CapB[c].xyz, w0=W-A; float len=H-2*rd, near=length(w0-float3(0,clamp(w0.y,0,len),0)); float self=W.y<F.y+.07?1:smoothstep(rd*1.6,rd*2.3,near); if(self<=0) continue;
      float D=max(1-L.y*L.y,.02), dd=dot(L,w0), sg=clamp((w0.y-L.y*dd)/D,0,len); float3 C=A+float3(0,sg,0); float tt=max(0,dot(C-W,L)); float ds=length(W+L*tt-C), pen=rd*.2+tt*.17; float k=1-smoothstep(max(0,rd*.75-pen*.6),rd*.85+pen,ds); k*=saturate(rd*2.8/(rd+tt*.4))*step(.01,tt); sh*=1-k*_CapB[c].w*self; } }
    return float4(lerp(1,ao,_AoK),sh,0,1); }
  float4 occblur(v2f i):SV_Target { float z=hz(i.u),W=0; float2 s=0; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ float2 c=i.u+float2(x,y)*1.5*_HZ_TexelSize.xy; float g=1/(.03+abs(hz(c)-z)/z); s+=tex2Dlod(_MainTex2,float4(c,0,0)).rg*g; W+=g; } return float4(s/W,0,1); }
  float4 occuse(v2f i):SV_Target { float2 px=_HZ_TexelSize.xy, q=i.u/px-.5,b=floor(q),k=q-b; float z=ln(i.u),W=1e-4; float2 s=0; for(int y=0;y<=1;y++) for(int x=0;x<=1;x++){ float2 o=float2(x,y),c=(b+o+.5)*px,l=1-abs(o-k); float g=(l.x*l.y+.01)/(.02+abs(hz(c)-z)/z); s+=tex2Dlod(_AoTex,float4(c,0,0)).rg*g; W+=g; } s/=W; if(_Dbg>1.5) return float4(s.x*3,s.y*3,0,1); return float4((s.x*s.y).xxx,1); }
  // ---------- 时域抗锯齿：每帧错开半个像素，和上一帧重投影后混合 ----------
  float3 yc(float3 c){ return float3(dot(c,float3(.25,.5,.25)),dot(c,float3(.5,0,-.5)),dot(c,float3(-.25,.5,-.25))); } float3 cy(float3 c){ return float3(c.x+c.y-c.z,c.x+c.z,c.x-c.y-c.z); }
  float3 tmp(float3 c){ return c/(1+max(c.r,max(c.g,c.b))); } float3 inv(float3 c){ return c/max(1-max(c.r,max(c.g,c.b)),1e-3); }
  float3 cur(float2 u){ return yc(tmp(tex2Dlod(_MainTex2,float4(u,0,0)).rgb)); }
  float3 hist(float2 u){ float2 S=_Hist_TexelSize.zw,p=u*S,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1-.5*f)),w1=1+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,a=(c-1)/S,b=(c+w2/w)/S,d=(c+2)/S; float3 o=0; float k=0; 
    #define H(U,V,Q) { float q=Q; o+=tex2Dlod(_Hist,float4(U,V,0,0)).rgb*q; k+=q; }
    H(b.x,a.y,w.x*w0.y) H(a.x,b.y,w0.x*w.y) H(b.x,b.y,w.x*w.y) H(d.x,b.y,w3.x*w.y) H(b.x,d.y,w.x*w3.y) return max(o/k,0); }
  // 时域超分：_Jit 是这一帧画面的偏移（像素），_In 是低分辨率尺寸；输出是全分辨率，按采样点到像素的距离决定信多少
  float4 _Jit,_In; struct two { float4 a:SV_Target0; float4 b:SV_Target1; }; two both(float3 c){ two o; o.a=o.b=float4(c,1); return o; } two taa(v2f i) {
    float2 u=i.u,S=_In.xy,px=_In.zw,p0=u*S+_Jit.xy,cell=floor(p0),f=cell+.5-p0; float3 a=0,M=0,V=0; float W=0,z=raw((cell+.5)*px); float2 best=0; float w0=0;
    [unroll] for(int y=-1;y<=1;y++) [unroll] for(int x=-1;x<=1;x++){ float2 o=float2(x,y),c=(cell+.5+o)*px; float3 q=cur(c); float2 d=f+o; float w=exp(-2.2*dot(d,d)); a+=q*w; W+=w; if(x==0&&y==0) w0=w; M+=q; V+=q*q; if((x+y)&1) continue; float e=raw(c);
    #if defined(UNITY_REVERSED_Z)
      if(e>z){ z=e; best=o; }
    #else
      if(e<z){ z=e; best=o; }
    #endif
    } a/=W; M/=9; float3 sd=sqrt(max(V/9-M*M,0)); float2 uz=u+best*px; float4 p=mul(_IVP,float4(uz*2-1,NZ(z),1)); p/=p.w; float4 c=mul(_PVP,float4(p.xyz,1)); float2 v=c.xy/c.w*.5+.5-uz, h=u+v; if(_Rst>.5||any(h<0)||any(h>1)||c.w<=0) return both(inv(cy(a)));
    float3 H0=yc(tmp(hist(h))), d0=H0-M, e0=sd*1.2+.0015; float t=max(1,max(abs(d0.x/e0.x),max(abs(d0.y/e0.y),abs(d0.z/e0.z)))); H0=M+d0/t; float sp=length(v*S), up=saturate(_Hist_TexelSize.z*px.x-1), k2=lerp(.075,.16,saturate(sp*.08)); k2=lerp(k2,.35,saturate(t*.12-.5)); k2*=lerp(1,.25+1.1*w0,up); return both(max(inv(cy(lerp(H0,a,k2))),0)); }
  float4 copy(v2f i):SV_Target { return float4(tex2Dlod(_MainTex2,float4(i.u,0,0)).rgb,1); }
  // ---------- 多级泛光、菜单景深 ----------
  float4 down(v2f i):SV_Target { float2 p=_MainTex_TexelSize.xy; float3 c=tex2D(_MainTex,i.u).rgb*4; c+=tex2D(_MainTex,i.u+p).rgb+tex2D(_MainTex,i.u-p).rgb+tex2D(_MainTex,i.u+float2(p.x,-p.y)).rgb+tex2D(_MainTex,i.u+float2(-p.x,p.y)).rgb; return float4(c/8,1); }
  float4 up(v2f i):SV_Target { float2 p=_MainTex_TexelSize.xy; float3 c=0; c+=(tex2D(_MainTex,i.u+float2(p.x,0)).rgb+tex2D(_MainTex,i.u-float2(p.x,0)).rgb+tex2D(_MainTex,i.u+float2(0,p.y)).rgb+tex2D(_MainTex,i.u-float2(0,p.y)).rgb)*2+tex2D(_MainTex,i.u+p).rgb+tex2D(_MainTex,i.u-p).rgb+tex2D(_MainTex,i.u+float2(p.x,-p.y)).rgb+tex2D(_MainTex,i.u+float2(-p.x,p.y)).rgb+tex2D(_MainTex,i.u).rgb*4; return float4(c/16*_Dir.x,1); }
  float coc(float2 u){ float z=hz(u); return saturate((z-_Dir.x)/_Dir.y)*step(_Dir.x,z)+saturate((_Dir.x*.6-z)/_Dir.x)*step(z,_Dir.x*.6); }
  float4 bokeh(v2f i):SV_Target { float c0=coc(i.u); float3 s=tex2Dlod(_MainTex,float4(i.u,0,0)).rgb; float W=1; for(int k=1;k<28;k++){ float a=k*2.3999632,r=sqrt(k/28.)*.016; float2 c=i.u+float2(cos(a)*_Pj.y/_Pj.x,sin(a))*r*c0; float w=coc(c)>=c0*.5?1:.05; float3 q=min(tex2Dlod(_MainTex,float4(c,0,0)).rgb,12); w*=1+dot(q,.33)*.8; s+=q*w; W+=w; } return float4(s/W,c0); }
  float4 calm(v2f i):SV_Target { float z=ln(i.u),W=0; float4 s=0; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ float2 o=float2(x,y),c=i.u+o*_FogA_TexelSize.xy; float g=exp(-dot(o,o)*.5)/(.04+abs(ln(c)-z)/z); s+=tex2Dlod(_FogA,float4(c,0,0))*g; W+=g; } return s/W; }
  float4 mixf(v2f i):SV_Target { float2 px=_FogTex_TexelSize.xy, q=i.u/px-.5,b=floor(q),k=q-b; float z=ln(i.u),W=1e-4; float4 s=0; for(int y=0;y<=1;y++) for(int x=0;x<=1;x++){ float2 o=float2(x,y),c=(b+o+.5)*px,l=1-abs(o-k); float g=(l.x*l.y+.01)/(.02+abs(ln(c)-z)/z); s+=tex2Dlod(_FogTex,float4(c,0,0))*g; W+=g; } return s/W; }
  float4 bright(v2f i):SV_Target { float2 p=_MainTex_TexelSize.xy; float3 c=(min(tex2D(_MainTex,i.u+p).rgb,6)+min(tex2D(_MainTex,i.u-p).rgb,6)+min(tex2D(_MainTex,i.u+float2(p.x,-p.y)).rgb,6)+min(tex2D(_MainTex,i.u+float2(-p.x,p.y)).rgb,6))*.25; float l=max(c.r,max(c.g,c.b)); return float4(c*(smoothstep(.5,1.6,l)*.8+.05),1); }
  float4 blur(v2f i):SV_Target { float2 d=_Dir*_MainTex_TexelSize.xy; float3 c=tex2D(_MainTex,i.u).rgb*.227; c+=(tex2D(_MainTex,i.u+d*1.385).rgb+tex2D(_MainTex,i.u-d*1.385).rgb)*.316; c+=(tex2D(_MainTex,i.u+d*3.231).rgb+tex2D(_MainTex,i.u-d*3.231).rgb)*.0703; return float4(c,1); }
  float lu(float3 c){ c=c/(1+c); return dot(c,float3(.299,.587,.114)); } float3 tx(float2 u){ return tex2Dlod(_MainTex,float4(u,0,0)).rgb; }
  float3 aa(float2 u){ float2 px=_MainTex_TexelSize.xy; float3 m=tx(u); float a=lu(tx(u-px)),b=lu(tx(u+float2(px.x,-px.y))),c=lu(tx(u+float2(-px.x,px.y))),d=lu(tx(u+px)),e=lu(m),lo=min(e,min(min(a,b),min(c,d))),hi=max(e,max(max(a,b),max(c,d))); if(hi-lo<max(.03,hi*.12)) return _Shp>.01?m*clamp(1+(e*4-a-b-c-d)/max(e*4,.02)*_Shp,.97,1.03):m; float2 v=float2(-((a+b)-(c+d)),(a+c)-(b+d)); float r=1/(min(abs(v.x),abs(v.y))+max((a+b+c+d)*.03125,.0078)); v=clamp(v*r,-6,6)*px; float3 p=.5*(tx(u-v*.1667)+tx(u+v*.1667)),q=p*.5+.25*(tx(u-v*.5)+tx(u+v*.5)); float l=lu(q); return l<lo||l>hi?p:q; }
  float3 aces(float3 v){ v=float3(dot(v,float3(.59719,.35458,.04823)),dot(v,float3(.076,.90834,.01566)),dot(v,float3(.0284,.13383,.83777))); float3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.432951)+.238081; v=a/b; return saturate(float3(dot(v,float3(1.60475,-.53108,-.07367)),dot(v,float3(-.10208,1.10813,-.00605)),dot(v,float3(-.00327,-.07276,1.07602)))); }
  float4 final(v2f i):SV_Target {
    float2 u=i.u,k=u-.5; float R=length(k*float2(1.2,1)),tm=_T%200; float2 w=u; if(_Mad>.02){ float A=atan2(k.y,k.x); w+=k*sin(R*17-tm*2.1+sin(A*3+tm*.7)*2)*.016*_Mad*smoothstep(.12,.6,R)+float2(sin(u.y*9+tm*1.3),cos(u.x*8-tm*1.1))*.0035*_Mad; } w-=k*_Pun*.05*R; float3 c=aa(w); if(_Dofk>0){ float4 b=tex2D(_Dof,w); c=lerp(c,b.rgb,smoothstep(.05,.35,b.a)); } float ca=(_Mad*.010+_Pun*.012)*R; if(ca>.0004){ c.r=tx(w+k*ca).r; c.b=tx(w-k*ca).b; } c+=tex2D(_Bloom,w).rgb*.30; c=aces(c*_Ex*2.1+.0016); float y=dot(c,float3(.299,.587,.114)); c=lerp(y,c,lerp(1.08,.62,_Mad)); c*=lerp(1,float3(.86,1.06,.94),_Mad); c+=lerp(float3(-.002,.004,.012),float3(.014,.004,-.014),smoothstep(0,.55,y))*.9;
    c+=(frac(sin(dot(i.pos.xy+tm*61,float2(12.9898,78.233)))*43758.5453)-.5)*(.006+_Mad*.02)*(1-y*.6); float v=smoothstep(lerp(1.02,.78,_Mad),.26,length(k*float2(1.05,1))); c*=lerp(lerp(.55,.12,_Mad),1,v); if(_Mad>.3){ float A=atan2(k.y,k.x),tn=.5+.5*sin(A*9+sin(A*4+tm*.5)*2+R*9); c*=1-smoothstep(.36,.62,R+tn*.13)*(_Mad-.3)*1.25; } c=lerp(c,c*float3(1.1,.35,.3)+float3(.09,0,0),_Hurt*(1-v)); c=pow(max(c,0),1/2.2); return float4(GammaToLinearSpace(c),1); }
  ENDCG
  SubShader { ZTest Always ZWrite Off Cull Off
    Pass { CGPROGRAM
      #pragma target 3.5
      #pragma vertex vert
      #pragma fragment march
      ENDCG }
    Pass { CGPROGRAM
      #pragma vertex vert
      #pragma fragment calm
      ENDCG }
    Pass { Blend One SrcAlpha CGPROGRAM
      #pragma vertex vert
      #pragma fragment mixf
      ENDCG }
    Pass { CGPROGRAM
      #pragma vertex vert
      #pragma fragment bright
      ENDCG }
    Pass { CGPROGRAM
      #pragma vertex vert
      #pragma fragment blur
      ENDCG }
    Pass { CGPROGRAM
      #pragma target 3.5
      #pragma vertex vert
      #pragma fragment final
      ENDCG }
    Pass { CGPROGRAM
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment march
      ENDCG }
    Pass { CGPROGRAM
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment calm
      ENDCG }
    Pass { Blend One SrcAlpha CGPROGRAM
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment mixf
      ENDCG }
    Pass { CGPROGRAM // 9
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment halfz
      ENDCG }
    Pass { CGPROGRAM // 10
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment occ
      ENDCG }
    Pass { CGPROGRAM // 11
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment occblur
      ENDCG }
    Pass { Blend DstColor Zero CGPROGRAM // 12
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment occuse
      ENDCG }
    Pass { CGPROGRAM // 13
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment taa
      ENDCG }
    Pass { CGPROGRAM // 14
      #pragma target 3.5
      #pragma vertex tri
      #pragma fragment copy
      ENDCG }
    Pass { CGPROGRAM // 15
      #pragma target 3.5
      #pragma vertex vert
      #pragma fragment down
      ENDCG }
    Pass { Blend One One CGPROGRAM // 16
      #pragma target 3.5
      #pragma vertex vert
      #pragma fragment up
      ENDCG }
    Pass { CGPROGRAM // 17
      #pragma target 3.5
      #pragma vertex vert
      #pragma fragment bokeh
      ENDCG }
  } }
