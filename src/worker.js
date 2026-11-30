// Cloudflare Worker: routing po domenie (zastępuje vercel.json).
// krakroam.pl / www.krakroam.pl -> strona główna (www/index.html)
// app.krakroam.pl (i reszta)     -> apka (app.html)
// /audio                         -> strona sprzedaży (audio/index.html)
// Pliki statyczne (mp3, zdjęcia...) serwuje Cloudflare sam, bez tego kodu.
import { handleApi } from './api.js';

const MAIN_HOSTS = new Set(['krakroam.pl', 'www.krakroam.pl']);

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    if (path.startsWith('/api/')) return handleApi(request, env);
    const asset = (p) => env.ASSETS.fetch(new Request(new URL(p, url.origin), request));

    if (MAIN_HOSTS.has(url.hostname)) {
      if (path === '/www' || path === '/www/' || path === '/www/index.html') {
        return Response.redirect(url.origin + '/' + url.search, 302);
      }
      if (path === '/' || path === '/index.html') return asset('/www/');
    } else if (path === '/' || path === '/index.html') {
      return asset('/app');
    }
    if (path === '/audio') return asset('/audio/');
    return env.ASSETS.fetch(request);
  },
};
