# KrakRoam – mapa kodu dla Claude

Audio przewodnik po Krakowie: web-apka na telefon (GPS, mapa, punkty z MP3, trasy, linia prowadząca).
Sprzedaż przez QR w hotelach itp. → mail z linkiem i hasłem → dostęp 1–4 tyg.

## Zasady pracy
- **Oszczędzaj tokeny:** nie czytaj całego `app.html` (~7800 linii). Najpierw `grep -n`, potem czytaj tylko zakres linii (`sed -n 'A,Bp'`). Numery linii poniżej są przybliżone – szukaj po nazwie funkcji/nagłówku.
- Po większej zmianie (nowa sekcja, przeniesione funkcje, nowe pliki) **zaktualizuj ten plik**.
- Właściciel (Pektus) nie jest programistą: odpowiadaj **po polsku, krótko i prosto**.
- Wszystko projektujemy **pod telefony** (iOS Safari + Android Chrome).
- Zmiany **od razu na `main`** (Vercel auto-deploy), bez PR i bez pytania o zgodę. Przed pushem `git pull --rebase` (równolegle pracują inne wątki).
- Komentarze w kodzie piszemy po polsku.

## Struktura repo
| Ścieżka | Co to |
|---|---|
| `app.html` | Cała apka (HTML+CSS+JS w jednym pliku) → app.krakroam.pl |
| `www/index.html` (+`www/img/`) | Strona główna firmy → krakroam.pl. W tle rozjaśnione zdjęcia `#bgfx` zmieniane przy przewijaniu (skrypt na końcu pliku). Karty usług per język w JS `SERVICES` {pl,en,de} (każdy język ma inną ofertę), galeria `GALLERY` (zdjęcia z `foto/` + link do źródła Wikimedia), teksty `T` |
| `przewodnik/`, `en/guide/`, `de/reisefuehrer/` (+`sitemap.xml`, `robots.txt`) | Artykuły SEO o Krakowie (5 × pl/en/de, np. /przewodnik/wawel-zwiedzanie/ – każdy artykuł to folder z index.html). **Nie edytuj HTML ręcznie**: treść w `tools/przewodnik_{pl,en,de}.py`, potem `python3 tools/build_przewodnik.py` (generuje strony + sitemap; zdjęcia z `foto/`, źródła z `PHOTO_INFO`). Na stronie głównej sekcja `#przewodnik` + lista `GUIDE` w JS (przy nowym artykule dopisz też tam). `tools/` jest w `.assetsignore` |
| `regulamin/`, `prywatnosc/`, `zwroty/` (+ `en/terms|privacy|refunds/`, `de/agb|datenschutz|widerruf/`) | Strony prawne (szablon, nie porada prawna). **Nie edytuj HTML ręcznie**: treść i dane sprzedawcy (`FIRMA`: imię/nazwa, adres, NIP – puste = żółte pole „do uzupełnienia”) w `tools/build_prawne.py`, potem `python3 tools/build_prawne.py` (odświeża też sitemap). Adresy w `LEGAL` w `tools/build_przewodnik.py` (stopka artykułów + sitemap). Linki: stopka `www/index.html` i `/audio` (`data-legal` + `LEGAL` w JS), zdanie „Płacąc, akceptujesz…” pod przyciskiem płatności, w apce Ustawienia → `settings-terms-row`/`settings-privacy-row` (`LEGAL_URLS`). Bez checkboxa o utracie prawa odstąpienia (decyzja Pektusa) → klient ma 14 dni na zwrot |
| `audio/index.html` | (od 2026-12-03 „projekt 3”; od 2026-12-10 CZARNY motyw – kolory w `:root` + blok „czarny motyw” na końcu `<style>`, żółty odtwarzacz bez zmian: paski postępu jak w relacjach `#dots`/`.bars` + napis `#kick` (lista `kicks` w `T`), tytuł zmienia się ze slajdem `#hero`, telefon `.stage` (rozmiar z container query `cqh`; wysokość ekranu `--vh` zapamiętana w JS na górze body, żeby nie skakał przy przewijaniu) z żółtym odtwarzaczem lekko zachodzącym na dół telefonu; przyklejony pulsujący zielony pasek `.buybar`; telefon cały widoczny, odtwarzacz zachodzi ~18 px; niżej karta `.get` („Co dostajesz” `.pts`, przycisk `.buy2` w białej ramce, „Jak to działa” `.tl`), trasa `.rlist`, na końcu opis `.about`; paski `.bars` i napis `#kick` schowane; w tle rozjaśnione zdjęcia `#bgfx` zmieniane przy przewijaniu (`bgScroll`); na komputerze telefon po lewej, napis i przycisk po prawej, bez paska; ceny: zł po polsku, PLN en/de `CUR`) Strona sprzedaży („kup audioprzewodnik”) → `/audio` (`/kup` = 404). Od 2026-12-01 jedna oferta „cały Kraków”: 29 zł (przecena z 39), `PRICE`/`OLD_PRICE`; Kazimierz i Getto jako „wkrótce”. 3 próbki audio nad telefonami (z cichą muzyką w tle z `/muzyka`, lista `MUSIC`, `musicStart`/`musicStop`; głośność przez Web Audio jak w apce). Zrzuty w telefonach per język: `www/img/apka-<nazwa>[-en|-de].webp` (`shotLang`) |
| `audio/pl/`, `audio/en/`, `audio/de/` (+`dodatkowe/`) | Nagrania MP3 (mono, 64 kbps). Nazwa = pole `audio` w POINTS (de: lista `DE_AUDIO`) |
| `foto/<nazwa mp3>.webp`, `foto/mini/` | Zdjęcia do nagrań (max 800 px, WebP) i miniatury; `trasa-*.jpg` = zdjęcia tras |
| `muzyka/` | Muzyka w tle pod lektorem |
| `lib/leaflet-rotate-0.2.8.js` | Obracanie mapy (kopia lokalna, działa offline) |
| `sw.js` | Service worker: cache apki, bibliotek, kafelków (max 2500), audio. Przy zmianach podbij `VERSION` |
| `manifest.json`, `icon-*.png` | PWA / „Dodaj do ekranu głównego” |
| `vercel.json` | Routing na Vercelu (patrz niżej) |
| `src/api.js`, `src/mail.js` | Płatności: `/api/checkout` (Stripe Checkout), `/api/stripe-webhook` (kod KRK-XXXX-XXXX w D1 + mail Resend; zwrot wyłącza kod), `/api/redeem` (apka sprawdza kod), `/api/hit` (skan QR partnera), `/api/claim` (po płatności apka dostaje kod z `?paid_session=` i wchodzi sama). Cena 29,99 zł (`PRICE_GROSZE`=2999, przecena z 39,99, −25%) i 14 dni stałe na górze api.js; ta sama cena w audio/index.html (`PRICE`/`OLD_PRICE`/`DISC`) i www/index.html (SERVICES). Tabele D1 tworzą się same (`ensureSchema`). Sekrety w Cloudflare: STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, RESEND_API_KEY, MASTER_CODE (kod właściciela), opcj. MAIL_FROM, MAIL_BCC. Lokalnie `.dev.vars` (nie w repo) |
| `src/worker.js`, `wrangler.jsonc`, `.assetsignore`, `_headers` | Ten sam routing i cache na Cloudflare Workers (przenosiny z Vercela w toku). Zmieniasz routing → zmień w obu miejscach |

## Routing (vercel.json; na Cloudflare: src/worker.js + _headers)
- Host `krakroam.pl` / `www.krakroam.pl`: `/` → `/www/index.html`; `/www*` przekierowuje na `/`.
- Każdy inny host (app.krakroam.pl): `/` i `/index.html` → `/app.html`.
- `/audio` → `/audio/index.html`.
- Cache 1 dzień dla `/audio/:lang/*` i `/foto/*`; `sw.js` bez cache.
- DNS w OVH → projekt Vercel `krakroam-app`.
- (Pliki `krakroam-routing.md` i `krakroam-photos.md` były w starym projekcie; nie ma ich w repo – najważniejsze informacje są tutaj.)

## Zdjęcia
- Plik: `foto/<nazwa pliku mp3 bez .mp3>.webp`, kolejne zdjęcia tego samego nagrania: `_2`, `_3`…
- Wymiary w `PHOTO_FILES` (~l. 4309), podpisy i źródła w `PHOTO_INFO` (~l. 6166).
- Po podmianie zdjęć podbij `TRACK_PHOTO_VER` (~l. 4308) / `PHOTO_VER` (~l. 5773, zdjęcia tras).

## Mapa `app.html` (przybliżone linie)
**HTML/CSS**
- 1–27 head, motyw z localStorage; 28–1591 `<style>` (cały CSS)
- 1596 `#splash` (ekran ładowania), 1605 `#pw-screen` (hasło), 1616 `#a2hs-screen`, 1632 `#lang-menu`
- 1649 `#home-menu` (przycisk `#home-map-btn` = „Zwiedzaj bez trasy” → `startFreeRoam`), 1682 `#howto-screen`, 1706 `#district-menu` (karuzela tras), 1772 `#route-intro-screen`
- 1802 `#map`, 1808 `#nav-top-bar`, 1836 `#route-list-screen`, 1851 `#perm-screen`, 1876 `#gps-reminder`
- 1911 `#settings-screen` (widok mapy, dźwięk, język `settings-lang-row`, wyloguj `settings-logout-row`)
- 2092–2095 skrypty: Leaflet 1.9.4, markercluster, leaflet-rotate

**JS** (nagłówki sekcji to komentarze `/* ===… NAZWA`)
- ~2097 **KOD DOSTĘPU**: `redeemCode` (POST /api/redeem), `unlockApp`, `tryUnlock`, `lockApp`; localStorage `krakroam_unlocked`, `krakroam_code`, `krakroam_exp` (ważność, sprawdzana lokalnie). Link z maila `?code=` obsługuje `magicCode` na końcu skryptu
- ~2140 **Dodaj do ekranu głównego**: `maybeShowA2HS`, `getMobilePlatform`
- ~2184 **TŁUMACZENIA UI**: `TRANSLATIONS` {pl,en,de}, `t(key)`, `applyTranslations` (~2610), atrybuty `data-t`
- ~2456 **Tłumaczenia nazw zabytków/nagrań**: `PLACE_NAMES`, `TITLE_TR`, `trName`, `pointName`, `trackLabel`
- ~2693 **DANE PUNKTÓW**: `ROUTE_KEYS` (stare-miasto, kazimierz, free-roam), `CURRENT_ROUTE`, `POINTS_STARE_MIASTO` (~2742), `ROUTE_LINE_STARE_MIASTO` (~3347), `POINTS_KAZIMIERZ` (~3630; nagrania PL w `audio/pl/kazimierz/`, punkty z KML „Trasa #2 Kazimierz” + arkusz Pektusa), `ROUTE_LINE_KAZIMIERZ` (~3884), `POINTS`/`ROUTE_LINE` (~3885/3900)
- ~3903 **MAPA**: inicjalizacja Leaflet, kafelki `makeTileLayers`, `showTiles`, `KRAKOW_REGION`
- ~4075 **Doładowanie kafelków**: `prefetchTilesForArea`
- ~4157 **Dźwięki interfejsu** (Web Audio): obiekt `sfx`, `SOUNDS`, `updateSoundRow`
- ~4258 **Widok mapy / motyw**: `setMapMode`, `setTheme`; pinezki `makePinIcon`, `clusterIcon`, `syncExtras`; postęp `pointIsDone`, `PROGRESS_KEY`, `TRACKS_KEY`
- ~4563 **GPS**: `moveGpsMarkerSmoothly`, `gpsFrame` (wygładzanie), kompas `handleOrientation`, `startCompass`
  - **Szybki ruch** (`driveMode`, `setDriveMode`, `updateGpsSpeed`; tramwaj/auto/rower): włącza się przy > ~22 km/h, wyłącza po ~1 min wolnego ruchu. Wtedy kropka bez limitu 11 km/h, kierunek z GPS (`gpsCourseAt` wycisza kompas), zoom 16. Trasa nawigacji zawsze PIESZA.
  - **Mapa jedzie za Tobą**: `followUser`/`setFollow`/`followTick` (włącza: przycisk lokalizacji, start nawigacji; wyłącza: przeciągnięcie mapy, stuknięcie punktu, lot kamery gdzie indziej — wrapper `map.flyTo`, `map._kkFlyUntil`).
  - Filtr złych odczytów (dokładność > 120 m, skoki > 250 km/h), wznawianie GPS po powrocie do apki / ciszy > 20 s: `restartLocationWatch`, `onAppVisible`. Nawigacja liczona z wygładzonej pozycji `gpsFilteredLatLng()`; początek niebieskiej linii jedzie razem z kropką (w `gpsFrame`).
- ~4774 **Widok 3D**: `setViewMode3D`, `follow3D`
- Linia TRASY (złota, ciągła; `routeLinePath` ~5100): strzałki kierunku w STAŁYCH miejscach na trasie (`arrowSpots` co `ARROW_STEP_M` = 32 m); na danym zoomie co 1./2./4.… z nich (≥ `ARROW_MIN_PX` na ekranie), więc przy zoomie się nie przesuwają (`routeArrowLatLngs`, przeliczane na `zoomend`). Znacznika START nie ma (Pektus 2026-12-07: dezorientował)
- ~4862 **Linia prowadząca / nawigacja**: `drawGuideLine`, trasa PIESZA z dwóch serwerów naraz: `fetchFootOsrm` (FOSSGIS routed-foot) + `fetchFootValhalla` (pedestrian; NIE dodawać router.project-osrm.org = tylko auta), `requestWalkingRoute` (~4999), `routeSegmentTo`, `beginLocationFlow`, `startLocationTracking` (~5107)
- ~5184 **Przypomnienie o lokalizacji**: `updateGpsOffState`, `showPermHelp`, `retryLocationAccess`
- ~5287 **Pasek nawigacji (góra)**: `startNavigation` (~5343), `stopNavigation`, `showArrivalToast`, `nextMainPoint`, `updateNextPointBtn`
- ~5524 **Obracanie mapy**: `resetNorth`, `straightenMap`
- ~5603 **Menu dzielnic/tras**: `selectDistrict`, `ROUTE_INTRO_CONTENT`, `openRouteIntro` (lektor: `NARRATORS`), karuzela, `openHomeMenu`, wybór języka i start apki (~6040–6087)
- Przyciski mapy: `#btn-stack` z kapsułą `#gps-group` (lokalizacja `#locate-btn` + ludzik `#nav-top-peek` przeniesiony z `#nav-top-bar`); przycisk Menu `#brand` siedzi w `#sheet` nad panelem (jak licznik `#route-progress`)
- Zwinięty panel (`#sheet.peek`) = pływająca karta mini-odtwarzacza `#sheet-peek-bar` (miniatura `#peek-thumb`, czas `#peek-time`, paski `.is-playing`); treść ustawia `updatePeekLabel`
- ~6117 **SHEET (panel punktu)**: `PHOTO_INFO`, `updateTrackPhoto`, przeglądarka zdjęć `openPhotoViewer`, przeciąganie panelu, `openSheet` (~6743), `renderTrackList`, `loadTrack` (~6829)
- ~6856 **AUDIO PLAYER**: `togglePlayPause`, postęp trasy `markPointDone`, `renderRouteList` (lista punktów; w free roam pogrupowana trasami: nagłówki `.rl-route`), autoplay `setAutoplay`, odzyskiwanie po błędzie, `goTrack`, `setVolume`, prędkość `applyPlaybackRate`
- ~7534 **Muzyka w tle**: `MUSIC_TRACKS`, `MUSIC_LEVEL`, `musicFadeTo`, `musicSync`, `updateMusicUI`
- ~7769 **Przycisk „Wstecz” na Androidzie**

## Klucze localStorage
`krakroam_unlocked`, `krakroam_code`, `krakroam_exp`, `krakroam_lang`, `krakroam_route`, `krakroam_theme`, `krakroam_sfx`, `krakroam_tracks_all`, `krakroam_autoplay_v2`, `krakroam_volume`, `krakroam_rate`, `krakroam_a2hs_dismissed`.

## Dodawanie punktu / nagrania (skrót)
1. MP3 do `audio/pl/` (i `audio/en/`), nazwa = pole `audio` w obiekcie punktu w `POINTS_…`.
2. Tłumaczenie nazwy (en + de) do `PLACE_NAMES` / `TITLE_TR`.
3. Zdjęcie do `foto/` + miniatura `foto/mini/`, wpis w `PHOTO_FILES` i `PHOTO_INFO`.

## Języki
- Apka, strona www i /audio: **pl, en, de**. Każdy nowy tekst dopisz we wszystkich trzech (`TRANSLATIONS`, `T` w www/audio, `PLACE_NAMES`/`TITLE_TR`, `ROUTE_INTRO_CONTENT`, `PHOTO_INFO` cap/desc).
- Nagrania: pl, en (lektor Ellis) i de (lektor Viktor; Stare Miasto komplet: 73 główne + 50 dodatkowych, lista `DE_AUDIO`, dodatkowe jako `dodatkowe/<nazwa PL>`). Gdy brak niemieckiego nagrania, po niemiecku gra **angielskie** (getter `audio` przy `EN_AUDIO`/`DE_AUDIO`; próbki na /audio tak samo).

- Hosting: Cloudflare Workers (git → auto deploy z main). Sekrety w Cloudflare → Runtime variables and secrets.
