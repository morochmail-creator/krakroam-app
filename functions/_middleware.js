// Cloudflare Pages: routing po domenie (zastępuje vercel.json).
// krakroam.pl / www.krakroam.pl -> strona główna (www/index.html)
// app.krakroam.pl (i reszta)     -> apka (app.html)
// /audio                         -> strona sprzedaży (audio/index.html)
const MAIN_HOSTS = new Set(['krakroam.pl', 'www.krakroam.pl']);

export async function onRequest(context) {
  const { request, env, next } = context;
  const url = new URL(request.url);
  const host = url.hostname;
  const path = url.pathname;

  const asset = (p) => env.ASSETS.fetch(new Request(new URL(p, url.origin), request));

  if (MAIN_HOSTS.has(host)) {
    if (path === '/www' || path === '/www/' || path === '/www/index.html') {
      return Response.redirect(url.origin + '/' + url.search, 302);
    }
    if (path === '/' || path === '/index.html') return asset('/www/');
  } else if (path === '/' || path === '/index.html') {
    return asset('/app');
  }
  if (path === '/audio') return asset('/audio/');
  return next();
}
