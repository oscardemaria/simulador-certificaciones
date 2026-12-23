/* Uso sin conexión: guarda la página y todos los bancos en el teléfono.
   Con red siempre se usa la versión del servidor; la copia guardada solo responde si no hay red o tarda demasiado.
   Si cambias la lista BASE, sube el número de CACHE. */
const CACHE = 'simulador-1', FUENTES = 'simulador-fuentes', ESPERA = 4000;
const BASE = ['./', 'extraer-pdf.js', 'vendor/pdfjs/pdf.min.js', 'vendor/pdfjs/pdf.worker.min.js',
  'manifest.webmanifest', 'iconos/icono-192.png', 'iconos/icono-512.png'];
const abs = p => new URL(p, self.registration.scope).href;

async function bajar(cache, ruta) {
  const r = await fetch(abs(ruta), { cache: 'no-cache' });
  if (!r.ok) throw new Error(ruta + ': HTTP ' + r.status);
  await cache.put(abs(ruta), r);
}

/* deja en el teléfono la última versión de cada banco y quita los que ya no están en el índice */
async function sincronizar() {
  const cache = await caches.open(CACHE), idx = abs('bancos/index.json');
  let lista, conRed = true;
  try { await bajar(cache, 'bancos/index.json'); } catch (e) { conRed = false; }
  try { lista = await (await cache.match(idx)).json(); } catch (e) { return { listos: 0, total: 0 }; }
  const rutas = lista.map(b => (b.ruta || '') + 'banco.json');
  if (conRed) {
    await Promise.all(rutas.map(r => bajar(cache, r).catch(() => {})));
    const vigentes = new Set([idx, ...rutas.map(abs)]);
    for (const k of await cache.keys())
      if (k.url.startsWith(abs('bancos/')) && k.url.endsWith('.json') && !vigentes.has(k.url)) await cache.delete(k);
  }
  /* topologías de los laboratorios: se bajan una sola vez, porque cada banco puede traer varias */
  if (conRed) await Promise.all(lista.filter(b => b.laboratorios).map(async b => {
    try {
      const banco = await (await cache.match(abs((b.ruta || '') + 'banco.json'))).json();
      const imgs = banco.preguntas.filter(q => q.tipo === 'laboratorio').flatMap(q => q.imagenes || []).filter(i => !i.startsWith('data:'));
      for (const i of imgs) if (!await cache.match(abs((b.ruta || '') + i))) await bajar(cache, (b.ruta || '') + i);
    } catch (e) { /* se completa en la próxima visita */ }
  }));
  const hay = await Promise.all(rutas.map(r => cache.match(abs(r))));
  return { listos: hay.filter(Boolean).length, total: rutas.length };
}

self.addEventListener('install', e => e.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  await Promise.all(BASE.map(r => bajar(cache, r)));
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('simulador-') && k !== CACHE && k !== FUENTES) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener('message', e => {
  if (e.data === 'sincronizar') e.waitUntil(sincronizar().then(r => e.source.postMessage(r)));
});

async function primeroRed(e) {
  const cache = await caches.open(CACHE), req = e.request;
  const guardada = await cache.match(req, { ignoreSearch: true });
  const red = fetch(req).then(async r => {
    if (r.ok && r.status === 200) await cache.put(req.url.split(/[?#]/)[0], r.clone());
    return r;
  });
  if (!guardada) return red;
  e.waitUntil(red.catch(() => {}));
  const tarde = new Promise(ok => setTimeout(ok, ESPERA, guardada));
  return Promise.race([red.then(r => r.ok ? r : guardada, () => guardada), tarde]);
}

async function primeroCopia(req) {
  const cache = await caches.open(FUENTES), guardada = await cache.match(req);
  if (guardada) return guardada;
  const r = await fetch(req);
  if (r.ok || r.type === 'opaque') await cache.put(req, r.clone());
  return r;
}

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) e.respondWith(primeroCopia(e.request));
  else if (u.href.startsWith(self.registration.scope)) e.respondWith(primeroRed(e));
});
