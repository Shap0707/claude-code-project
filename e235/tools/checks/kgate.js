// platform doors of the Keihin line against the doors of its trains; and which side opens
const E=__e235,r=E.route,T=E.trains,THREE=await import('three'),{doorsAt,SETS}=await import('./trains.js'),out=[],m=new THREE.Matrix4(),v=new THREE.Vector3();
for(const [id,k,mk] of [['k0','kT1','T'],['k0','kY1','Y'],['k1','kT2','T'],['k1','kY2','Y'],['k0','kS1','S'],['k1','kS2','S']]){const q=T.tt.S.find(z=>z.id===id),t=q.t0+q.P.marks[mk]+6;T.set(t<0?t+150:t,0,r.ST.gate);const e=T.live.find(z=>z.q===q&&doorsAt(z)),d=doorsAt(e);
 const D=[];for(let n=1;n<=10;n++){T.seat(e,n,m);const c=n===1||n===10,b=n===10;for(const x of c?[-7.41,-2.47,2.47,6.055]:[-7.41,-2.47,2.47,7.41]){v.set(b?-x:x,1.5,d.side*1.47).applyMatrix4(m);D.push([v.x,v.z])}}
 let w=0,lat=[9,0],n=0;for(const i of r.ST.own[k]){const l=r.ST.leaves[i],a=l.path.off(l.s,l.l);let b=9;for(const c of D){const p=l.path.near(c[0],c[1]);const ds=Math.abs(p.s-l.s);if(ds<b){b=ds;var g=Math.abs(l.l)-Math.abs(p.lat),same=Math.sign(p.lat)===Math.sign(l.l)}}w=Math.max(w,b);lat=[Math.min(lat[0],g),Math.max(lat[1],g)];n+=same?1:0}
 out.push(`${id} ${mk}: open ${d.o.toFixed(2)} side ${d.side} doors ${D.length} gates ${r.ST.own[k].length} same side ${n} worst offset ${w.toFixed(3)} m, gap car-gate ${lat.map(x=>x.toFixed(2))}`)}
return out.join('\n');
