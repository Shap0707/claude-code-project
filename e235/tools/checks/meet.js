// any two trains closer than their widths allow, over a long time
const E=__e235,r=E.route,T=E.trains,{running,SETS}=await import('./trains.js'),tt=T.tt,o={},bad=[],n={};let min=9,where='';
const pts=(p,s,half,w,id)=>{const a=[];for(let d=-half;d<=half;d+=4){const S=s+d;if(S<0||S>p.len)continue;p.at(S,o);a.push([o.x,o.z,w,id])}return a};
for(let t=0;t<=1500;t+=1.5){const L=running(tt,t,0),g=new Map();const all=[];for(const e of L){n[e.q.id]=(n[e.q.id]||0)+1;all.push(...pts(e.q.p,e.s,(e.C.n*e.C.P)/2+(e.set==='s'?2:0),e.set==='s'?1.70:1.48,e.q.id+e.i))}
 for(const q of all){const k=Math.round(q[0]/6);(g.get(k)||g.set(k,[]).get(k)).push(q)}
 for(const q of all){const k=Math.round(q[0]/6);for(const c of[k-1,k,k+1])for(const u of g.get(c)||[]){if(u[3]<=q[3])continue;const d=Math.hypot(q[0]-u[0],q[1]-u[1])-q[2]-u[2];if(d<min){min=d;where=q[3]+'/'+u[3]+' t'+t+' x'+q[0].toFixed(0)}if(d<.25)bad.push(q[3]+'/'+u[3]+' t'+t+' x'+q[0].toFixed(0)+' '+d.toFixed(2))}}}
const main=[];for(const id in tt.tr){let m=99,x=0;const p=tt.tr[id];for(let s=0;s<p.len;s+=4){p.at(s,o);const q=r.main.near(o.x,o.z);if(q.s>1&&q.s<r.main.len-1&&Math.abs(q.lat)<m){m=Math.abs(q.lat);x=o.x}}main.push(id+' '+m.toFixed(2)+'@'+x.toFixed(0))}
return 'closest gap '+min.toFixed(2)+' '+where+'\nbad '+bad.length+' '+bad.filter((b,i)=>i%Math.ceil(bad.length/12)===0).join('; ')+'\nfrom our own track: '+main.join(' ')+'\ncounts '+JSON.stringify(n);
