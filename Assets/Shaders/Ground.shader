Shader "Fog/Ground" { // 湿石板路、铺石、泥地，积水映出灯火
  SubShader { Tags { "Queue"="Geometry+1" } Pass { CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 3.5
    #include "Fog.cginc"
    #include "Ssr.cginc"
    float _Dbg; sampler2D _Mask,_Ao,_SandC,_SandN,_CobC,_CobN,_StoC,_StoN;
    struct v2f { float4 pos:SV_POSITION; float3 w:TEXCOORD0; };
    v2f vert(float4 p:POSITION){ v2f o; o.w=p.xyz; o.pos=UnityWorldToClipPos(p.xyz); return o; }
    float4 frag(v2f i):SV_Target {
      float2 w=float2(i.w.x,-i.w.z), U=float2(w.x/240+.5,.5-w.y/240); float3 k=tex2D(_Mask,U).rgb; float ao=tex2D(_Ao,U).r, big=tex2D(_SandC,w*.037).g*2.2, mid=tex2D(_SandC,w*.13+.4).g*2.2, h=.5; float2 cx=ddx(w),cy=ddy(w); float3 vd=_WorldSpaceCameraPos-i.w; float dist=length(vd); float3 col=0,nn=float3(0,0,1); float md=smoothstep(.35,.65,k.b+(mid-1)*.3), r=smoothstep(.35,.65,k.r)*(1-md), p=1-r-md, rel=0;
      if(_Pom>0&&dist<11){ // 视差：沿视线在高度图里步进，石缝和石面有真实的前后遮挡
        float2 dir=-float2(vd.x,-vd.z)/max(vd.y,.25); int L=r>p?(r>md?0:2):(p>md?1:2); float sc=L==0?.36:L==1?.3:.22, dep=(L==0?.055:L==1?.022:.03)*saturate((11-dist)/4), st=1/_Pom, y=1, hh=1, py=1, ph=1; float2 o=0,po=0; float2 gx=cx*sc,gy=cy*sc; [loop] for(int q=0;q<(int)_Pom;q++){ hh=L==0?tex2Dgrad(_CobC,(w+o)*sc,gx,gy).a:L==1?tex2Dgrad(_StoC,(w+o)*sc,gx,gy).a:tex2Dgrad(_SandC,(w+o)*sc,gx,gy).a; if(hh>=y) break; py=y; ph=hh; po=o; y-=st; o=dir*dep*(1-y); } float f=(hh-y)/max((hh-y)+(py-ph),1e-4); w+=lerp(o,po,saturate(f)); rel=saturate((11-dist)/4)*(1-hh); }
      if(r>.01){ float4 q=tex2Dgrad(_CobC,w*.36,cx*.36,cy*.36); col+=q.rgb*float3(.50,.52,.56)*r; nn.xy+=(tex2Dgrad(_CobN,w*.36,cx*.36,cy*.36).xy*2-1)*1.25*r; h=q.g*.8+q.a*.75; }
      if(p>.01){ float4 q=tex2Dgrad(_StoC,w*.3,cx*.3,cy*.3); col+=q.rgb*float3(.42,.42,.43)*p; nn.xy+=(tex2Dgrad(_StoN,w*.3,cx*.3,cy*.3).xy*2-1)*.9*p; h=lerp(h,q.g*1.5,p); }
      if(md>.01){ float4 q=tex2Dgrad(_SandC,w*.22,cx*.22,cy*.22); col+=q.rgb*float3(.24,.21,.15)*lerp(.7,1.2,mid*.5)*md; nn.xy+=(tex2Dgrad(_SandN,w*.22,cx*.22,cy*.22).xy*2-1)*1.2*md; h=lerp(h,q.g*1.3,md); }
      float pud=smoothstep(.432,.450,tex2Dbias(_SandC,float4(w*.037,0,2.5)).g*1.25+tex2Dbias(_SandC,float4(w*.011+.17,0,1.5)).g*1.1+(mid-.38)*.10+(ao-1)*.12-(h-.45)*.10), wet=saturate(.60+(big-.38)*1.7+pud*.5-md*.2); col*=lerp(1,.5,wet)*lerp(.35,1,ao)*(1-rel*.3); nn.xy*=lerp(1,.07,pud);
      Mtl m; m.rough=lerp(lerp(.86,.36,wet),.045,pud); m.c=lerp(col,col*.42+float3(.003,.005,.006),pud); m.metal=0; m.Ng=float3(0,1,0); m.N=normalize(float3(nn.x,nn.z,nn.y)); AOK=lerp(1-rel*.4,1,pud); float3 o=shade(m,i.w,i.w,1,1);
      float3 gd=normalize(i.w-_WorldSpaceCameraPos), rr=reflect(gd,m.N); rr.y=max(rr.y,.03); rr=normalize(rr); float3 acc=0; float st=lerp(1.4,.8,wet); for(int j=1;j<=5;j++){ float dd=st*j*j*.6+.5; acc+=max(giAt(i.w+rr*dd+float3(0,.25,0)).rgb-.12,0)*exp(-dd*.09); } acc*=.2; float fr=.035+.965*pow(1-max(dot(m.N,-gd),0),5); float3 rf=acc*fr*lerp(lerp(.5,3.0,wet*wet),.75,pud)*(1-m.rough*.6)*ao; float wk=saturate(pud+wet*.9-.32); if(_SsrN<=0||dist>=48) o*=1-pud*.45; if(_SsrN>0&&wk>.03&&dist<48){ float n1=ign(i.pos.xy,_Frame), n2=ign(i.pos.yx+31,_Frame); float3 Nr=normalize(lerp(float3(0,1,0),m.N,lerp(.42,1,pud))); float3 r0=reflect(gd,Nr); float3 rj=normalize(r0+(float3(n1,.5,n2)-.5)*lerp(.14,.012,pud)); rj.y=max(rj.y,.02); float4 s=ssr(i.w,rj,n1); float F=.03+.97*pow(1-max(dot(Nr,-gd),0),5); o*=1-pud*lerp(.40,.62,s.a); rf=lerp(rf,s.rgb*saturate(F*lerp(1.7,1.35,pud)+lerp(.015,.06,pud)),s.a*saturate(wk*1.8)*saturate((48-dist)/12)); }
      if(_Dbg>.5&&_Dbg<1.5){ float4 s=ssr(i.w,normalize(reflect(gd,float3(0,1,0))),0); return float4(s.a,wk,pud,1)*.5; } o+=rf; return float4(o,1); }
    ENDCG } } }
