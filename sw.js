const CACHE_NAME = 'btcast-v1';
const ASSETS = [
  './',
  './index.html',
  './dados.json',
  'https://cdn.jsdelivr.net/npm/fuse.js@6.6.2'
];

// Instalação: Guarda os ficheiros base no cache
self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
  );
});

// Estratégia: Tenta a rede, se falhar, usa o Cache
self.addEventListener('fetch', (e) => {
  e.respondWith(
    fetch(e.request).catch(() => caches.match(e.request))
  );
});