/* Service worker: after the first visit to the hosted page (e.g. GitHub Pages), everything is
   kept on the device, so the app opens and works with no internet connection.
   Bump VERSION whenever any file in FILES changes, so visitors get the new copy. */
const VERSION = 'smoke-portrait-v3';
const FILES = [
  './',
  'index.html',
  'manifest.webmanifest',
  'icon.svg',
  'lib/mediapipe-vision.js',
  'lib/mediapipe-wasm-loader.js',
  'lib/mediapipe-wasm-data.js',
  'lib/selfie-model-data.js',
  'lib/gifenc.js',
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// The page itself: network first (so updates show), cached copy when offline.
// Libraries and the model never change within a VERSION: cache first.
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req)
      .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put('index.html', copy)); return res; })
      .catch(() => caches.match('index.html')));
    return;
  }
  e.respondWith(caches.match(req).then(hit => hit || fetch(req)));
});
