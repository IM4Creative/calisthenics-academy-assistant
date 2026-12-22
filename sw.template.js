/* Calisthenics Academy Coach: offline support. The app shell is cached so it opens with no signal;
   pages come from the network first so updates arrive, fonts are cached after first use. */
const CACHE="cac-__VERSION__";
const SHELL=["./","./index.html","./manifest.webmanifest","./privacy.html","./icons/apple-touch-icon.png","./icons/icon-192.png","./icons/icon-512.png","./auth.js?v=__VERSION__","./firebase-config.js?v=__VERSION__"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:"reload"})))).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k.startsWith("cac-")&&k!=="cac-fonts"&&k!=="cac-coach"&&k!=="cac-libs").map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const r=e.request;if(r.method!=="GET")return;
  const u=new URL(r.url);
  if(r.mode==="navigate"&&u.pathname.endsWith("/privacy.html")){e.respondWith(fetch(r).catch(()=>caches.match("./privacy.html")));return}   // its own page: never saved over the app
  if(r.mode==="navigate"){
    e.respondWith(fetch(r,{cache:"no-store"}).then(res=>{const c=res.clone();caches.open(CACHE).then(k=>k.put("./index.html",c));return res}).catch(()=>caches.match("./index.html")));return}
  /* the coach's pictures: kept across app updates. A redrawn move has a new name, and its old file is thrown out. */
  if(u.origin===location.origin&&u.pathname.includes("/coach/")){e.respondWith(caches.open("cac-coach").then(k=>k.match(r).then(m=>m||fetch(r).then(async res=>{if(res.ok){const c=res.clone(),part=u.pathname.split("/").pop().split("."),old=(await k.keys()).filter(q=>{const p=new URL(q.url).pathname.split("/").pop().split(".");return p[0]===part[0]&&p[2]===part[2]});await Promise.all(old.map(q=>k.delete(q)));await k.put(r,c)}return res}))));return}
  if(u.origin===location.origin){e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{const c=res.clone();caches.open(CACHE).then(k=>k.put(r,c));return res})));return}
  if(u.hostname==="www.gstatic.com"&&u.pathname.startsWith("/firebasejs/")){e.respondWith(caches.open("cac-libs").then(k=>k.match(r).then(m=>m||fetch(r).then(res=>{k.put(r,res.clone());return res}))));return}
  if(/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)){
    e.respondWith(caches.open("cac-fonts").then(k=>k.match(r).then(m=>{const net=fetch(r).then(res=>{k.put(r,res.clone());return res}).catch(()=>m);return m||net})))}
});
