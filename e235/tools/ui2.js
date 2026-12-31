// usage: node shot.js w h out view[,car][,time][,opts] ...
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [,,w,h,out,...vs]=process.argv;const root='/home/user/e235/web';
const mime={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.jpg':'image/jpeg'};const three='/tmp/claude-0/s/278336192835/scratchpad/npm/node_modules/three/';
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url==='/'?'index.html':decodeURI(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:+w,height:+h}});p.on('console',m=>/error|warn/.test(m.type())&&console.log(m.type(),m.text().slice(0,300)));p.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,400)));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**',r=>r.fulfill({path:three+r.request().url().split('three@0.180.0/')[1],contentType:'text/javascript'}));await p.route('https://fonts.g*/**',r=>r.abort());
 await p.goto('http://localhost:'+srv.address().port+'/');await p.waitForFunction(()=>window.__frames>0,null,{timeout:80000});
 const ev=f=>p.evaluate(f); const res=[]; const ok=(n,c,x='')=>res.push((c?'ok  ':'FAIL')+' '+n+' '+x);
 const vis=()=>ev(()=>__e235.shown());
 await p.click('[data-n="4"]'); await p.click('[data-o="one"]'); let v=await vis(); ok('one car only',v.join()==='4',v.join()); await ev(()=>__e235.go('whole',true)); await p.waitForTimeout(700); await p.screenshot({path:out+'_one.png'});
 await p.click('[data-n="7"]'); v=await vis(); ok('one follows car',v.join()==='7',v.join()); await p.click('[data-v="front"]'); v=await vis(); ok('front picks an end car',v.join()==='11',v.join()); await p.click('[data-v="panto"]'); v=await vis(); ok('panto picks car 6',v.join()==='6',v.join());
 await p.click('[data-o="one"]'); v=await vis(); ok('all cars back',v.length===11);
 await p.click('[data-n="5"]'); await p.click('[data-o="walk"]'); const x0=await ev(()=>__e235.cam.position.x); await p.waitForFunction(x=>Math.abs(__e235.cam.position.x-x)>.4,x0,{timeout:40000}).then(()=>ok('walk moves',1),()=>ok('walk moves',0)); await p.screenshot({path:out+'_walk.png'});
 await ev(()=>{__e235.cam.position.x=20+8.55;__e235.ctl.target.x=20+9.3}); await p.waitForFunction(()=>__e235.ctl.target.x<__e235.cam.position.x-.2,null,{timeout:60000}).then(()=>ok('walk turns round',1),()=>ok('walk turns round',0)); 
 await p.click('[data-v="side"]'); ok('walk stops',await ev(()=>!__e235.on.walk));
 await p.keyboard.press('ArrowRight'); ok('key: next car',(await p.textContent('#who')).startsWith('4号車'),await p.textContent('#who')); await p.keyboard.press('ArrowLeft'); ok('key: back',(await p.textContent('#who')).startsWith('5号車'));
 const h0=(await p.locator('#c').boundingBox()).height; await p.click('#wide'); await p.waitForTimeout(400); const h1=(await p.locator('#c').boundingBox()).height; ok('wide view',h1>h0+60,h0+'>'+h1); await p.screenshot({path:out+'_wide.png'}); await p.keyboard.press('h'); ok('key: h restores',await p.locator('footer').isVisible());
 ok('wide button clear of the rest',await ev(()=>{const a=document.querySelector('#wide').getBoundingClientRect(),q=document.querySelector('#who'),r=document.createRange();r.selectNodeContents(q);const b=r.getBoundingClientRect(),f=document.querySelector('footer').getBoundingClientRect();return (a.left>b.right||a.top>b.bottom)&&a.bottom<=f.top&&a.right<=innerWidth}));
 console.log(res.join('\n')); await b.close();srv.close()});
