// usage: node shot.js w h out view[,car][,time][,opts] ...
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [,,w,h,out,...vs]=process.argv;const root='/home/user/e235/web';
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.jpg':'image/jpeg'};const three='/tmp/claude-0/s/278336192835/scratchpad/npm/node_modules/three/';
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url==='/'?'index.html':decodeURI(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:+w,height:+h}});p.on('console',m=>/error|warn/.test(m.type())&&console.log(m.type(),m.text().slice(0,300)));p.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,400)));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**',r=>r.fulfill({path:three+r.request().url().split('three@0.180.0/')[1],contentType:'text/javascript'}));await p.route('https://fonts.g*/**',r=>r.abort());
 await p.goto('http://localhost:'+srv.address().port+'/');await p.waitForFunction(()=>window.__frames>0,null,{timeout:80000});
 const ev=f=>p.evaluate(f); const res=[]; const ok=(n,c,x='')=>res.push((c?'ok  ':'FAIL')+' '+n+' '+x);
 const J=JSON.stringify, st=()=>ev(()=>({c:__e235.cam.position.toArray().map(v=>+v.toFixed(2)),who:document.querySelector('#who').textContent,a:{...__e235.a},f:window.__frames}));
 const sq=()=>p.evaluate(()=>[__frames,__e235.a.door,__e235.a.panto,__e235.a.dist]);
 await p.evaluate(()=>{__e235.on.one=true;document.querySelector('[data-n="3"]').click();__e235.go('bogie',true)});
 for(const [n,w] of [['door',()=>__e235.a.door===1],['panto',()=>__e235.a.panto===0]]){const a=await sq(),t=Date.now();await p.click('[data-o="'+n+'"]');const r=await p.waitForFunction(w,null,{timeout:45000}).then(()=>'ok  ',()=>'FAIL');const b=await sq();console.log(r,n,JSON.stringify(a),JSON.stringify(b),((Date.now()-t)/1000).toFixed(1)+' s')}
 await b.close();srv.close()});
