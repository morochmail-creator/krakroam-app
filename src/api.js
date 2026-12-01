// KrakRoam: płatności Stripe, kody dostępu (baza D1), maile (Resend).
// Sekrety (ustawia Pektus w Cloudflare, NIE w kodzie):
//   STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, RESEND_API_KEY
//   MASTER_CODE (opcjonalnie: kod właściciela do testów, działa rok)
// Zwykłe zmienne (opcjonalnie): MAIL_FROM, MAIL_BCC
import { mailFor } from './mail.js';

const PRICE_GROSZE = 2500;          // 25 zł
const ACCESS_DAYS = 14;             // ważność od zakupu
const DAY = 86400000;
const ALPHA = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // bez 0/O/1/I

const json = (obj, status = 200) => new Response(JSON.stringify(obj), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
});

let schemaReady = null;
function ensureSchema(db) {
  if (!schemaReady) {
    schemaReady = db.batch([
      db.prepare(`CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        session_id TEXT UNIQUE NOT NULL,
        payment_intent TEXT,
        email TEXT NOT NULL,
        route TEXT,
        lang TEXT,
        ref TEXT,
        amount INTEGER,
        created_at INTEGER NOT NULL,
        expires_at INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'active',
        emailed_at INTEGER
      )`),
      db.prepare('CREATE INDEX IF NOT EXISTS orders_pi ON orders(payment_intent)'),
      db.prepare(`CREATE TABLE IF NOT EXISTS attempts (ip TEXT NOT NULL, ts INTEGER NOT NULL)`),
      db.prepare(`CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ref TEXT NOT NULL, type TEXT NOT NULL, ts INTEGER NOT NULL)`),
    ]).catch((e) => { schemaReady = null; throw e; });
  }
  return schemaReady;
}

function newCode() {
  const b = crypto.getRandomValues(new Uint8Array(8));
  const s = Array.from(b, (x) => ALPHA[x % 32]).join('');
  return 'KRK-' + s.slice(0, 4) + '-' + s.slice(4);
}
const normCode = (c) => {
  const s = String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  const body = s.startsWith('KRK') ? s.slice(3) : s;
  return body.length === 8 ? 'KRK-' + body.slice(0, 4) + '-' + body.slice(4) : '';
};
const cleanRef = (r) => String(r || '').toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 40);
const okLang = (l) => (['pl', 'en', 'de'].includes(l) ? l : 'en');

async function stripe(env, path, params) {
  const res = await fetch('https://api.stripe.com/v1/' + path, {
    method: params ? 'POST' : 'GET',
    headers: {
      authorization: 'Bearer ' + env.STRIPE_SECRET_KEY,
      ...(params ? { 'content-type': 'application/x-www-form-urlencoded' } : {}),
    },
    body: params ? new URLSearchParams(params).toString() : undefined,
  });
  const data = await res.json();
  if (!res.ok) throw new Error('Stripe: ' + (data.error && data.error.message || res.status));
  return data;
}

const PRODUCT = {
  pl: 'KrakRoam – audioprzewodnik: Stare Miasto (14 dni)',
  en: 'KrakRoam – audio guide: Old Town (14 days)',
  de: 'KrakRoam – Audioguide: Altstadt (14 Tage)',
};

// POST /api/checkout {email, lang, ref} -> {url} (strona płatności Stripe)
async function checkout(req, env) {
  const body = await req.json().catch(() => ({}));
  const email = String(body.email || '').trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json({ error: 'bad_email' }, 400);
  if (!env.STRIPE_SECRET_KEY) return json({ error: 'not_configured' }, 503);
  const lang = okLang(body.lang);
  const ref = cleanRef(body.ref);
  const origin = new URL(req.url).origin;
  const meta = { route: 'old', lang, ref };
  const params = {
    mode: 'payment',
    customer_email: email,
    locale: lang,
    'line_items[0][quantity]': '1',
    'line_items[0][price_data][currency]': 'pln',
    'line_items[0][price_data][unit_amount]': String(PRICE_GROSZE),
    'line_items[0][price_data][product_data][name]': PRODUCT[lang],
    success_url: 'https://app.krakroam.pl/?paid_session={CHECKOUT_SESSION_ID}&lang=' + lang,
    cancel_url: origin + '/audio?lang=' + lang,
  };
  for (const [k, v] of Object.entries(meta)) {
    params['metadata[' + k + ']'] = v;
    params['payment_intent_data[metadata][' + k + ']'] = v;
  }
  const s = await stripe(env, 'checkout/sessions', params);
  if (ref && env.DB) { await ensureSchema(env.DB); await env.DB.prepare('INSERT INTO events (ref,type,ts) VALUES (?,?,?)').bind(ref, 'checkout', Date.now()).run(); }
  return json({ url: s.url });
}

// podpis webhooka Stripe (HMAC-SHA256)
async function verifyStripe(raw, header, secret) {
  if (!header || !secret) return false;
  const parts = Object.fromEntries(header.split(',').map((p) => p.split('=')));
  const t = parts.t, sig = parts.v1;
  if (!t || !sig || Math.abs(Date.now() / 1000 - Number(t)) > 600) return false;
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const mac = new Uint8Array(await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(t + '.' + raw)));
  const hex = Array.from(mac, (b) => b.toString(16).padStart(2, '0')).join('');
  if (hex.length !== sig.length) return false;
  let d = 0;
  for (let i = 0; i < hex.length; i++) d |= hex.charCodeAt(i) ^ sig.charCodeAt(i);
  return d === 0;
}

async function sendMail(env, order) {
  if (!env.RESEND_API_KEY) throw new Error('brak RESEND_API_KEY');
  const m = mailFor(order);
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { authorization: 'Bearer ' + env.RESEND_API_KEY, 'content-type': 'application/json' },
    body: JSON.stringify({
      from: env.MAIL_FROM || 'KrakRoam <onboarding@resend.dev>',
      to: [order.email],
      reply_to: env.MAIL_REPLY_TO || 'krakroam@gmail.com',
      ...(env.MAIL_BCC ? { bcc: [env.MAIL_BCC] } : {}),
      subject: m.subject, html: m.html, text: m.text,
    }),
  });
  if (!res.ok) throw new Error('Resend ' + res.status + ' ' + (await res.text()).slice(0, 200));
}

async function fulfill(env, session) {
  const db = env.DB;
  const email = (session.customer_details && session.customer_details.email) || session.customer_email;
  const md = session.metadata || {};
  const now = Date.now();
  let row = await db.prepare('SELECT * FROM orders WHERE session_id=?').bind(session.id).first();
  if (!row) {
    for (let i = 0; i < 5 && !row; i++) {
      const code = newCode();
      await db.prepare(`INSERT OR IGNORE INTO orders
        (code,session_id,payment_intent,email,route,lang,ref,amount,created_at,expires_at)
        VALUES (?,?,?,?,?,?,?,?,?,?)`)
        .bind(code, session.id, session.payment_intent || null, email, md.route || 'old', okLang(md.lang),
          cleanRef(md.ref), session.amount_total || PRICE_GROSZE, now, now + ACCESS_DAYS * DAY).run();
      row = await db.prepare('SELECT * FROM orders WHERE session_id=?').bind(session.id).first();
    }
  }
  if (row && !row.emailed_at) {
    await sendMail(env, row);
    await db.prepare('UPDATE orders SET emailed_at=? WHERE id=?').bind(Date.now(), row.id).run();
  }
}

// POST /api/stripe-webhook
async function webhook(req, env) {
  const raw = await req.text();
  if (!(await verifyStripe(raw, req.headers.get('stripe-signature'), env.STRIPE_WEBHOOK_SECRET))) {
    return new Response('bad signature', { status: 400 });
  }
  const ev = JSON.parse(raw);
  const obj = ev.data.object;
  if (ev.type === 'checkout.session.completed' || ev.type === 'checkout.session.async_payment_succeeded') {
    if (obj.payment_status === 'paid') await fulfill(env, obj);
  } else if (ev.type === 'charge.refunded') {
    // zwrot: wyłączamy kod (a sprzedaż nie liczy się do prowizji)
    if (obj.refunded && obj.payment_intent) {
      await env.DB.prepare("UPDATE orders SET status='refunded' WHERE payment_intent=?").bind(obj.payment_intent).run();
    }
  }
  return json({ received: true });
}

// POST /api/redeem {code} -> {ok, expires} | {ok:false, reason}
async function redeem(req, env) {
  const body = await req.json().catch(() => ({}));
  const ip = req.headers.get('cf-connecting-ip') || 'x';
  const now = Date.now();
  const n = await env.DB.prepare('SELECT COUNT(*) c FROM attempts WHERE ip=? AND ts>?').bind(ip, now - 60000).first();
  if (n && n.c >= 15) return json({ ok: false, reason: 'rate' }, 429);
  const raw = String(body.code || '').trim();
  if (env.MASTER_CODE && raw.toUpperCase() === String(env.MASTER_CODE).toUpperCase()) {
    return json({ ok: true, expires: now + 365 * DAY });
  }
  const code = normCode(raw);
  const row = code ? await env.DB.prepare('SELECT status, expires_at FROM orders WHERE code=?').bind(code).first() : null;
  if (!row) {
    await env.DB.prepare('INSERT INTO attempts (ip,ts) VALUES (?,?)').bind(ip, now).run();
    if (Math.random() < 0.02) await env.DB.prepare('DELETE FROM attempts WHERE ts<?').bind(now - 3600000).run();
    return json({ ok: false, reason: 'invalid' });
  }
  if (row.status !== 'active') return json({ ok: false, reason: 'refunded' });
  if (row.expires_at < now) return json({ ok: false, reason: 'expired' });
  return json({ ok: true, expires: row.expires_at });
}

// POST /api/claim {session_id} -> {ok, code, expires} (po płatności apka od razu dostaje kod)
async function claim(req, env) {
  const body = await req.json().catch(() => ({}));
  const sid = String(body.session_id || '');
  if (!/^cs_[A-Za-z0-9_]{10,200}$/.test(sid)) return json({ ok: false, reason: 'invalid' }, 400);
  let row = await env.DB.prepare('SELECT code, status, expires_at FROM orders WHERE session_id=?').bind(sid).first();
  if (!row) {
    // webhook jeszcze nie doszedł: pytamy Stripe i jeśli opłacone, realizujemy od razu
    const s = await stripe(env, 'checkout/sessions/' + sid);
    if (s.payment_status !== 'paid') return json({ ok: false, reason: 'pending' });
    try { await fulfill(env, s); } catch (e) { console.error('claim fulfill', e && e.message); }
    row = await env.DB.prepare('SELECT code, status, expires_at FROM orders WHERE session_id=?').bind(sid).first();
  }
  if (!row) return json({ ok: false, reason: 'pending' });
  if (row.status !== 'active') return json({ ok: false, reason: 'refunded' });
  return json({ ok: true, code: row.code, expires: row.expires_at });
}

// POST /api/hit {ref} -> liczy skan kodu QR partnera
async function hit(req, env) {
  const body = await req.json().catch(() => ({}));
  const ref = cleanRef(body.ref);
  if (ref) await env.DB.prepare('INSERT INTO events (ref,type,ts) VALUES (?,?,?)').bind(ref, 'scan', Date.now()).run();
  return json({ ok: true });
}

export async function handleApi(req, env) {
  const path = new URL(req.url).pathname;
  if (req.method !== 'POST') return json({ error: 'method' }, 405);
  try {
    if (!env.DB) return json({ error: 'no_db' }, 503);
    await ensureSchema(env.DB);
    if (path === '/api/checkout') return await checkout(req, env);
    if (path === '/api/stripe-webhook') return await webhook(req, env);
    if (path === '/api/redeem') return await redeem(req, env);
    if (path === '/api/claim') return await claim(req, env);
    if (path === '/api/hit') return await hit(req, env);
    return json({ error: 'not_found' }, 404);
  } catch (e) {
    console.error('api error', path, e && e.message);
    return json({ error: 'server' }, 500);
  }
}
