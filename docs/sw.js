const V='mahfuzati-20c939bda8a3',FILES=["./", "abu-dhuayb.html", "abu-tammam.html", "amr-ibn-kulthum.html", "antara.html", "errors.html", "farazdaq.html", "fonts/amiri-400-arabic.woff2", "fonts/amiri-400-latin.woff2", "fonts/amiri-700-arabic.woff2", "fonts/amiri-700-latin.woff2", "fonts/noto-arabic.woff2", "fonts/noto-latin.woff2", "ibn-mutayr.html", "ibn-zaydun.html", "ibn-zurayq.html", "icons/apple-touch-icon.png", "icons/favicon-32.png", "icons/icon-192.png", "icons/icon-512.png", "imru-al-qays.html", "index.html", "jarir.html", "jundi-san-francisco.html", "kuthayyir.html", "manifest.webmanifest", "maysun.html", "mutammim.html", "samawal.html", "sawad.html", "tihami.html", "umar-rabia.html", "umm-mabad.html"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 const page=r.mode==='navigate'||r.destination==='document';
 if(page){e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));}return res;})
  .catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./index.html'))));return;}
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));}return res;})));});
