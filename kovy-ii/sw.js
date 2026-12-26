// Uloží stránku po prvním otevření, aby šla otevřít i bez signálu.
// Vždy zkusí nejdřív aktuální verzi ze sítě, uložená se použije jen když síť nejde.
const SKLAD='kovy-ii';
self.addEventListener('install',e=>{e.waitUntil(caches.open(SKLAD).then(c=>c.add(new Request('./',{cache:'reload'}))).catch(()=>{}));self.skipWaiting();});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);
 if(e.request.method!=='GET'||u.origin!==location.origin||e.request.mode!=='navigate')return;
 e.respondWith(fetch(e.request).then(o=>{if(o.ok&&/\/(index\.html)?$/.test(u.pathname)){const k=o.clone();e.waitUntil(caches.open(SKLAD).then(c=>c.put('./',k)));}return o;}).catch(()=>caches.open(SKLAD).then(c=>c.match('./')).then(o=>o||Response.error())));
});
