// 현장 툴킷 오프라인 캐시: 인터넷이 되면 새 버전을 받고, 안 되면 저장된 버전으로 열기
const C='fieldkit-v32';
const CORE=['./','index.html','manifest.webmanifest','icon.svg','icon-192.png','icon-512.png','apple-touch-icon.png','apps/crane.html','apps/people.html','apps/law.html','apps/sgr.enc','apps/msds.html','apps/ncr.enc','apps/dwg.html','apps/sad.html','apps/site3d.html'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET'||new URL(r.url).origin!==location.origin) return;
  e.respondWith((async()=>{
    const c=await caches.open(C); const key=r.url.split('?')[0];
    try{ const res=await Promise.race([fetch(r,{cache:'no-cache'}),new Promise((_,j)=>setTimeout(()=>j(0),(r.mode==='navigate'||/index\.html$|\/$/.test(key))?12000:6000))]);
      if(res&&res.ok) c.put(key,res.clone()); return res; }
    catch(_){ const hit=await c.match(key,{ignoreSearch:true})||await c.match(r,{ignoreSearch:true}); if(hit) return hit; throw _; }
  })());
});
