const C='winterhut-b86e30fe9629';
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.add(new Request('./',{cache:'reload'}))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('winterhut-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.mode!=='navigate')return;
e.respondWith((async()=>{const oud=await caches.match('./');
const net=fetch(e.request).then(r=>{if(r.ok)return r;throw 0});
if(!oud)return net;
return Promise.race([net,new Promise((_,f)=>setTimeout(f,3000))]).catch(()=>oud)})())});
