// how far every fixed camera stands from the trains that may pass it
const E=__e235,r=E.route,tt=E.trains.tt,o={},T={main:r.main,inner:r.others[0].p,...tt.tr},out=[];const L=[];for(const k in E.WATCH)E.WATCH[k].forEach((q,i)=>L.push([k+i,q,k==='s']));E.PASS.forEach((q,i)=>L.push(['pass'+i,q]));for(const k in E.CAM)L.push([k,E.CAM[k][0]]);
for(const [n,q,sh] of L){const w=r.main.off(r.sT+q[0],q[1],q[2]);let b=[9e9];const near=[];for(const k in T){const m=T[k].near(w[0],w[2]);if(m.s<=1||m.s>=T[k].len-1)continue;const h=/^[sdap]/.test(k)?r.hs(w[0]):0,half=/^[sdap]/.test(k)?1.7:1.48,g=Math.abs(m.lat)-half,y=w[1]+(sh?r.hs(w[0]):0)-h;if(y<5.6&&y>0&&g<b[0])b=[g,k];if(Math.abs(m.lat)<14)near.push(k+' '+m.lat.toFixed(1))}
const P=r.ST.roof(w[0],w[2]);out.push(n.padEnd(7)+JSON.stringify(q)+' free '+b[0].toFixed(2)+' '+b[1]+(P!==null?' UNDER ROOF '+P.toFixed(1):'')+' | '+near.join(', '))}
return out.join('\n');
