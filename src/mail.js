// Treść maila z kodem dostępu (pl / en / de).
const T = {
  pl: {
    subject: 'Twój dostęp do audioprzewodnika KrakRoam',
    hi: 'Dziękujemy za zakup!', open: 'Otwórz audioprzewodnik', codeLbl: 'Twój kod dostępu (gdyby przycisk nie zadziałał):', linkLbl: 'Link do apki (możesz skopiować):',
    valid: (d) => `Dostęp działa do ${d} (14 dni od zakupu).`,
    tip: 'Wskazówka: otwórz link na telefonie i dodaj apkę do ekranu głównego. Najlepiej pobrać trasę przez Wi‑Fi, zanim wyjdziesz na miasto.',
    help: 'Pytania? Napisz: krakroam@gmail.com',
  },
  en: {
    subject: 'Your KrakRoam audio guide access',
    hi: 'Thank you for your purchase!', open: 'Open the audio guide', codeLbl: 'Your access code (in case the button does not work):', linkLbl: 'App link (you can copy it):',
    valid: (d) => `Your access is valid until ${d} (14 days from purchase).`,
    tip: 'Tip: open the link on your phone and add the app to your home screen. It is best to load the route over Wi‑Fi before you head out.',
    help: 'Questions? Write to: krakroam@gmail.com',
  },
  de: {
    subject: 'Dein Zugang zum KrakRoam Audioguide',
    hi: 'Vielen Dank für deinen Kauf!', open: 'Audioguide öffnen', codeLbl: 'Dein Zugangscode (falls der Button nicht funktioniert):', linkLbl: 'App-Link (zum Kopieren):',
    valid: (d) => `Dein Zugang ist gültig bis ${d} (14 Tage ab Kauf).`,
    tip: 'Tipp: Öffne den Link auf dem Handy und füge die App zum Startbildschirm hinzu. Lade die Route am besten per WLAN, bevor du losgehst.',
    help: 'Fragen? Schreib an: krakroam@gmail.com',
  },
};

export function mailFor(order) {
  const lang = T[order.lang] ? order.lang : 'en';
  const t = T[lang];
  const date = new Date(order.expires_at).toLocaleDateString(lang === 'pl' ? 'pl-PL' : lang === 'de' ? 'de-DE' : 'en-GB',
    { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Warsaw' });
  const link = `https://app.krakroam.pl/?code=${encodeURIComponent(order.code)}&lang=${lang}`;
  const html = `<!doctype html><html><body style="margin:0;background:#f4efe6;font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:#1c1812">
<div style="max-width:480px;margin:0 auto;padding:28px 20px">
<div style="font-size:26px;font-weight:800;margin-bottom:18px">Krak<span style="color:#c98f10">Roam</span></div>
<p style="font-size:18px;font-weight:700;margin:0 0 8px">${t.hi}</p>
<p style="margin:0 0 22px;line-height:1.5">${t.valid(date)}</p>
<p style="margin:0 0 22px"><a href="${link}" style="display:block;text-align:center;background:#1fb85a;color:#fff;text-decoration:none;font-weight:800;font-size:18px;padding:16px;border-radius:999px">${t.open}</a></p>
<p style="margin:0 0 6px;font-size:14px;color:#6b6356">${t.codeLbl}</p>
<p style="margin:0 0 22px;font-size:24px;font-weight:800;letter-spacing:2px">${order.code}</p>
<p style="margin:0 0 6px;font-size:14px;color:#6b6356">${t.linkLbl}</p>
<p style="margin:0 0 22px;font-size:14px;word-break:break-all"><a href="https://app.krakroam.pl" style="color:#1c1812">https://app.krakroam.pl</a></p>
<p style="margin:0 0 14px;font-size:14px;line-height:1.5;color:#6b6356">${t.tip}</p>
<p style="margin:0;font-size:14px;color:#6b6356">${t.help}</p>
</div></body></html>`;
  const text = `${t.hi}\n\n${t.valid(date)}\n\n${t.open}: ${link}\n\n${t.codeLbl}\n${order.code}\n\n${t.linkLbl} https://app.krakroam.pl\n\n${t.help}`;
  return { subject: t.subject, html, text };
}
