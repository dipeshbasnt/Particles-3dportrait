/* Service worker: after the first visit to the hosted page (e.g. GitHub Pages), everything is
   kept on the device, so the app opens and works with no internet connection.
   Bump VERSION whenever a file in FILES changes, and LIB only when a file in BIG changes. */
const VERSION = 'smoke-portrait-v9';          // the app: small files, changes often
// The person finder (engine + model, about 22 MB) lives in its own store with its own name,
// which changes only when those files change. Before, every app update re-downloaded it.
const LIB = 'smoke-portrait-lib-1';            // bump only when a file in BIG changes
const FILES = [
  './',
  'index.html',
  'manifest.webmanifest',
  'icon.svg',
  'lib/gifenc.js',
  'lib/fonts/jost.woff2',
  'lib/fonts/cormorant-garamond-italic.woff2',
];
const BIG = [
  'lib/mediapipe-vision.js',
  'lib/mediapipe-wasm-loader.js',
  'lib/mediapipe-wasm-data.js',
  'lib/selfie-model-data.js',
];
const isBig = url => BIG.some(f => url.endsWith('/' + f));

self.addEventListener('install', e => {
  // With data saver on (or a 2G connection) the 22 MB are not fetched up front: they are kept
  // the first time a photo is processed instead (see fetch below).
  const c = self.navigator && navigator.connection;
  const frugal = !!(c && (c.saveData || /2g/.test(c.effectiveType || '')));
  e.waitUntil(Promise.all([
    caches.open(VERSION).then(cache => cache.addAll(FILES)),
    frugal ? null : caches.open(LIB).then(async cache => {
      for (const f of BIG) {
        if (await cache.match(f)) continue;                     // already kept
        const old = await caches.match(f);                      // kept by an older version of the app
        if (old) await cache.put(f, old); else await cache.add(f);
      }
    }),
  ]).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== LIB).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// The page itself: network first (so updates show), cached copy when offline.
// Everything else never changes within its store: cache first. The person finder is kept
// the first time it is used, if it was not fetched at install.
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req)
      .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put('index.html', copy)); return res; })
      .catch(() => caches.match('index.html')));
    return;
  }
  if (isBig(req.url)) {
    e.respondWith(caches.open(LIB).then(c => c.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) c.put(req, res.clone());
      return res;
    }))));
    return;
  }
  e.respondWith(caches.match(req).then(hit => hit || fetch(req)));
});
