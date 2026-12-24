float4 _Sway; // x 开关 y 时间 z 蓄力
float3 sway(float3 p,float3 n){ if(_Sway.x<.5) return p; float t=_Sway.y,w=_Sway.z; float3 q=p; q+=n*(sin(t*1.6+p.y*4+p.x*3)*.045+sin(t*2.7+p.z*6-p.y*3)*.03); q.xz*=1+sin(t*1.1+p.y*2)*.035-w*.12; q.y*=1+sin(t*1.3)*.04+w*.2; return q; }
