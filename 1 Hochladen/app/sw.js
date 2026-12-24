// Hält die App ohne Netz am Laufen: zuerst immer die neue Version aus dem Netz, sonst der letzte gespeicherte Stand.
const NAME = 'snowscout-1';
const DATEIEN = ['./', 'app.css', 'app.js', 'data.json', 'berg.webp', 'manifest.webmanifest',
  'fonts/geist-latin-400-normal.woff2', 'fonts/geist-latin-500-normal.woff2', 'fonts/geist-latin-600-normal.woff2'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(NAME).then(c => c.addAll(DATEIEN)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(l => Promise.all(l.filter(n => n.startsWith('snowscout-') && n !== NAME).map(n => caches.delete(n))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(antwort => {
    if (antwort.ok) {
      const kopie = antwort.clone();
      e.waitUntil(caches.open(NAME).then(c => c.put(e.request, kopie)));
    }
    return antwort;
  }).catch(async () => (await caches.match(e.request, { ignoreSearch: true })) || Response.error()));
});
