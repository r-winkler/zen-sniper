// Service worker of Zen Sniper: keeps the page, three.js and all assets in a cache so that the game can be
// installed as an app and played without a network.
//   page (index.html)   network first, cache as fallback: updates arrive as soon as there is a network
//   assets              cache first, refreshed in the background: a changed file shows up on the next start
//   three.js from CDN   cache first: the address contains the version
// Raise CACHE when files are removed or renamed, so that old entries are cleared.
const CACHE = 'zen-sniper-1';
const THREE_URL = 'https://cdn.jsdelivr.net/npm/three@0.187.0/';
const FILES = [
  './', 'manifest.webmanifest', 'assets/icon-192.png',
  THREE_URL + 'build/three.module.js', THREE_URL + 'build/three.core.js', THREE_URL + 'examples/jsm/loaders/GLTFLoader.js', THREE_URL + 'examples/jsm/utils/BufferGeometryUtils.js',
  'assets/real/firs_snow.webp',
  'assets/real/firs.webp',
  'assets/real/frame_steel.glb',
  'assets/real/frame_wood.glb',
  'assets/real/gong.glb',
  'assets/real/grass.png',
  'assets/real/ground_far.jpg',
  'assets/real/ground.jpg',
  'assets/real/rifle.glb',
  'assets/real/rifle_smallbore.glb',
  'assets/real/rocks.glb',
  'assets/real/sky_evening.jpg',
  'assets/real/sky_fog.jpg',
  'assets/real/sky.jpg',
  'assets/real/sky_rain.jpg',
  'assets/real/sky_winter.jpg',
  'assets/real/stand.glb',
  'assets/real/stand_range.glb',
  'assets/real/wood.jpg',
];

self.addEventListener('install', e => {
  // one by one, so that a single missing file does not stop the installation
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(FILES.map(f => c.add(f).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url), own = url.origin === location.origin, cdn = req.url.startsWith(THREE_URL);
  if (!own && !cdn) return;
  const store = res => { if (res && (res.ok || res.type === 'opaque')) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); } return res; };
  if (own && (req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('.html'))) {
    e.respondWith(fetch(req).then(store).catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match('./'))));
  } else {
    e.respondWith(caches.match(req).then(hit => {
      const fresh = fetch(req).then(store).catch(() => hit);
      if (hit && own) e.waitUntil(fresh);               // refresh own files in the background
      return hit || fresh;
    }));
  }
});
