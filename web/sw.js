"use strict";
// Shell only. Never cache API requests or personal scenario data.
const CACHE = "reserve-shell-0.3";
const FILES = ["/","/style.css","/app.js","/manifest.webmanifest","/icon-192.png","/icon-512.png","/example.json","/promotion.json"];
self.addEventListener("install", e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES))));
self.addEventListener("activate", e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith("reserve-shell-")&&k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=="GET"||u.origin!==self.location.origin||!FILES.includes(u.pathname))return;
  e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));
});
