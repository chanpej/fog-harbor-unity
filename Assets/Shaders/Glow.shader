Shader "Fog/Glow" { // 不受光：灯窗、彩窗、发光点、剪影
  Properties { _Tint("颜色",Vector)=(1,1,1,1) _MainTex("贴图",2D)="white"{} _Vc("顶点色",Float)=0 _Cut("镂空",Float)=0 _Room("房间",Float)=0 }
  SubShader { Tags { "Queue"="Geometry" } Pass { CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #include "UnityCG.cginc"
    float4 _Tint; sampler2D _MainTex; float _Vc,_Cut; struct v2f { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float3 c:TEXCOORD1; float3 w:TEXCOORD2; };
    v2f vert(float4 p:POSITION,float2 uv:TEXCOORD0,float4 c:COLOR){ v2f o; o.pos=UnityObjectToClipPos(p); o.uv=uv; o.w=mul(unity_ObjectToWorld,p).xyz; o.c=_Vc>0?c.rgb:1; return o; }
    float _Room; float h1(float3 p){ return frac(sin(dot(p,float3(12.9898,78.233,37.719)))*43758.5453); }
    /// 窗里的房间：不用建模，按视线和虚拟房间的墙面求交，走动时能看到纵深
    float3 room(float3 w,float3 c){
      float3 d=w-_WorldSpaceCameraPos; float dist=length(d); d/=dist; float3 N=normalize(cross(ddx(w),ddy(w))); if(dot(N,d)>0) N=-N; if(abs(N.y)>.5||dist>34) return c*(abs(N.y)>.5?1:.72*lerp(1,.16,smoothstep(45,150,dist)));
      float3 R=float3(3.3,2.9,3.3), a=w-N*.04, id=floor(a/R), lo=id*R, hi=lo+R, t3=(lerp(lo,hi,step(0,d))-a)/(abs(d)<1e-4?1e-4:d); float t=min(t3.x,min(t3.y,t3.z)); float3 q=a+d*t, f=(q-lo)/R; float k=h1(id), k2=h1(id+7.7);
      float3 L=lo+R*float3(.3+.4*k,.82,.3+.4*k2), v=q-L; float att=1/(.35+dot(v,v)*.55); float3 wall=lerp(float3(.75,.55,.34),lerp(float3(.55,.60,.42),float3(.62,.36,.28),k2),step(.45,k)); float u=t3.y<=t?0:(t3.x<=t?f.z:f.x);
      if(t3.y<=t) wall=d.y>0?float3(.85,.74,.55):float3(.22,.13,.07)*(.75+.5*step(.5,frac((f.x+f.z)*6))); else { wall*=.9+.1*step(.5,frac(u*11)); wall=lerp(wall,float3(.20,.11,.06),step(f.y,.30)); float2 g=abs(float2(u-.5-(k-.5)*.3,f.y-.60))-float2(.13+.05*k2,.10); wall=lerp(wall,g.x<-.018&&g.y<-.018?float3(.10,.13,.12)*(1+k):float3(.5,.34,.12),step(max(g.x,g.y),0)); wall=lerp(wall,float3(.16,.09,.05),step(abs(u-.2-k2*.6),.10+.08*k)*step(f.y,.52)*step(.4,k2)); }
      float b=dot(c,float3(.3,.5,.2)); float3 o=wall*att*c*2.1+c*exp(-dot(cross(L-a,d),cross(L-a,d))*26)*(dot(L-a,d)>0?1.4:0); o=lerp(o,c*.72,.16); return lerp(o,c*.72,smoothstep(16,34,dist)); }
    float4 frag(v2f i):SV_Target { float4 t=tex2D(_MainTex,i.uv); if(_Cut>0) clip(t.a-_Cut); float3 o=t.rgb*i.c*_Tint.rgb; if(_Room>1.5){ // 远景楼房：墙面按楼层和开间排窗，少数亮着
        float3 N=normalize(cross(ddx(i.w),ddy(i.w))); if(abs(N.y)<.08&&i.w.y>1.5){ float2 g=float2(abs(N.x)>abs(N.z)?i.w.z:i.w.x,i.w.y-1.2)/float2(2.3,3.0), id=floor(g), f=frac(g); float k=h1(float3(id,floor(dot(i.w,abs(N))*.2))); float2 a=abs(f-.5)-float2(.18,.25); float on=step(max(a.x,a.y),0)*step(.86,k)*step(.035,abs(f.x-.5)); o+=lerp(float3(1.5,.62,.16),float3(1.1,.75,.35),frac(k*37))*on*(.35+.65*frac(k*91)); } }
      else if(_Room>.5) o=room(i.w,o); return float4(o,1); }
    ENDCG } } }
