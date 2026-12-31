// usage: node shot.js w h out view[,car][,time][,opts] ...
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [,,w,h,out,...vs]=process.argv;const root='/home/user/e235/web';
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.jpg':'image/jpeg'};const three='/tmp/claude-0/s/278336192835/scratchpad/npm/node_modules/three/';
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url==='/'?'index.html':decodeURI(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:+w,height:+h}});p.on('console',m=>/error|warn/.test(m.type())&&console.log(m.type(),m.text().slice(0,300)));p.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,400)));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**',r=>r.fulfill({path:three+r.request().url().split('three@0.180.0/')[1],contentType:'text/javascript'}));await p.route('https://fonts.g*/**',r=>r.abort());
 await p.goto('http://localhost:'+srv.address().port+'/');await p.waitForFunction(()=>window.__frames>0,null,{timeout:80000});
 const ev=f=>p.evaluate(f); const res=[]; const ok=(n,c,x='')=>res.push((c?'ok  ':'FAIL')+' '+n+' '+x);
 const J=JSON.stringify, st=()=>ev(()=>({c:__e235.cam.position.toArray().map(v=>+v.toFixed(2)),who:document.querySelector('#who').textContent,a:{...__e235.a},f:window.__frames}));
 await ev(()=>{__e235.on.one=true;document.querySelector('[data-n="3"]').click();__e235.go('bogie',true)}); await p.click('[data-o="door"]'); await p.waitForFunction(()=>__e235.a.door===1,null,{timeout:30000}).then(()=>ok('door opens',1),()=>ok('door opens',0));
 await p.click('[data-o="panto"]'); await p.waitForFunction(()=>__e235.a.panto===0,null,{timeout:30000}).then(()=>ok('panto lowers',1),()=>ok('panto lowers',0));
 await p.click('[data-o="run"]'); await p.waitForFunction(()=>__e235.a.door===0&&__e235.a.dist>.2,null,{timeout:40000}).then(()=>ok('run closes doors, moves',1),()=>ok('run closes doors, moves',0)); await p.click('[data-o="run"]');
 await p.click('[data-o="light"]'); ok('light off',await p.getAttribute('[data-o="light"]','aria-pressed')==='false'); await p.click('[data-o="light"]'); await p.click('[data-o="cut"]'); await ev(()=>__e235.go('side',true)); await p.waitForTimeout(900); await p.screenshot({path:out+'_cut.png'}); await p.click('[data-o="cut"]');
 console.log(res.join('\n'));
 await b.close();srv.close()});
