// Service Worker — حزمة PWA محلية (مسودة، لم تُنشر ولم تُختبر في متصفح)
// المشروع: zombie-siege-3d | الكاش مُصدَّر: zombie-siege-3d-pwa-v2-e4c5bf5c
// الدمج: انسخ ملفات الحزمة إلى جذر المستودع بجوار index.html ثم سجّل sw.js (انظر install.js)
const CACHE = 'zombie-siege-pwa-v3-embedded';
const PREFIX = 'zombie-siege-3d-';
function isOwnCache(k) { return k.startsWith(PREFIX) && k !== CACHE && k !== CDN_CACHE && KEEP.indexOf(k) === -1; }
const CDN_CACHE = 'zombie-siege-3d-cdn-v2';
const KEEP = [CACHE, CDN_CACHE];
const CDN_PREFIXES = ['https://cdn.jsdelivr.net/npm/three@0.160.0/', 'https://raw.githubusercontent.com/Papyszoo/CC0-Public-Domain-Models/main/'];
function isCDN(url) { return CDN_PREFIXES.some(function (p) { return url.indexOf(p) === 0; }); }
const CORE = ["./", "./index.html", "./offline.html", "./manifest.json", "./icon.svg", "./install.js", "./models/index.js"];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => Promise.all(CORE.map(u=>c.add(u).catch(()=>null)))));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter(isOwnCache).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  if (isCDN(req.url)) {
    e.respondWith(caches.open(CDN_CACHE).then((cache) => cache.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        if (res && (res.ok || res.type === 'opaque')) cache.put(req, res.clone());
        return res;
      });
    })));
    return;
  }
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req).catch(() => caches.match('./offline.html').then((r) => r || caches.match('./index.html')))
    );
    return;
  }
  e.respondWith(
    caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      const copy = res.clone();
      caches.open(CACHE).then((c) => c.put(req, copy));
      return res;
    }).catch(() => hit))
  );
});


/* update: activate the new SW immediately so fixes reach installed clients */
self.addEventListener("install", function () { self.skipWaiting(); });
