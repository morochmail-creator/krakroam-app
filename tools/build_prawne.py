#!/usr/bin/env python3
"""Generuje strony prawne KrakRoam w 3 językach: regulamin, prywatność i cookies, zwroty (odstąpienie).

Uruchom z katalogu repo:  python3 tools/build_prawne.py   (odświeża też sitemap.xml)
Adresy: LEGAL w tools/build_przewodnik.py (/regulamin/, /en/terms/, /de/agb/ itd.).

UWAGA: to szablon przygotowany na podstawie typowych wymogów (ustawa o prawach konsumenta,
ustawa o świadczeniu usług drogą elektroniczną, RODO), a nie porada prawna. Przed startem
sprzedaży warto, żeby przejrzał go prawnik lub księgowy.

DANE SPRZEDAWCY: uzupełnij FIRMA poniżej (None = na stronie widać żółte pole „do uzupełnienia”).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_przewodnik as bp
from build_przewodnik import LEGAL, LEGAL_LABEL, LANGS, SITE, esc

FIRMA = {
    'name': 'KrakRoam',  # np. 'Jan Kowalski' albo 'Jan Kowalski KrakRoam' (imię i nazwisko / nazwa firmy z CEIDG)
    'address': '',     # '' = wiersz ukryty (Pektus 2026-12-01: brak adresu); np. 'ul. Przykładowa 1/2, 30-001 Kraków'
    'nip': '',         # brak NIP (Pektus 2026-12-01); np. '1234567890'; przy działalności nierejestrowanej wpisz '' (wiersz zniknie)
}
MAIL = 'krakroam@gmail.com'
DATE = {'pl': '1 grudnia 2026', 'en': '1 December 2026', 'de': '1. Dezember 2026'}

TODO = {
    'pl': {'name': 'IMIĘ I NAZWISKO / NAZWA FIRMY – do uzupełnienia', 'address': 'ADRES – do uzupełnienia', 'nip': 'NIP – do uzupełnienia'},
    'en': {'name': 'FULL NAME / COMPANY NAME – to be completed', 'address': 'ADDRESS – to be completed', 'nip': 'TAX ID (NIP) – to be completed'},
    'de': {'name': 'NAME / FIRMA – wird ergänzt', 'address': 'ANSCHRIFT – wird ergänzt', 'nip': 'STEUERNUMMER (NIP) – wird ergänzt'},
}
NIP_LABEL = {'pl': 'NIP', 'en': 'Tax ID (NIP)', 'de': 'Steuernummer (NIP)'}

def firma(lang, key):
    v = FIRMA[key]
    return esc(v) if v else '<mark>[%s]</mark>' % TODO[lang][key]

def seller_block(lang):
    rows = [firma(lang, 'name')]
    if FIRMA['name'] != 'KrakRoam':
        rows.append('KrakRoam')
    if FIRMA['address'] != '':
        rows.append(firma(lang, 'address'))
    if FIRMA['nip'] != '':
        rows.append('%s: %s' % (NIP_LABEL[lang], firma(lang, 'nip')))
    rows.append('E-mail: <a href="mailto:%s">%s</a>' % (MAIL, MAIL))
    return '<p class="box">' + '<br>'.join(rows) + '</p>'

# ---------------------------------------------------------------- treść
# Każda strona: tytuł, opis (meta), lista sekcji (nagłówek, HTML).
# W tekstach: {SELLER} = blok z danymi, {MAIL}, {TERMS}/{PRIVACY}/{REFUND} = adresy stron, {AUDIO} = strona sprzedaży.

PAGES = {}

PAGES['terms'] = {
'pl': ('Regulamin', 'Regulamin audioprzewodnika KrakRoam: zakup dostępu, kod KRK, płatności, reklamacje i zwroty.', [
 ('1. Kto sprzedaje', '<p>Sklep i aplikację KrakRoam (krakroam.pl, app.krakroam.pl) prowadzi:</p>{SELLER}<p>Regulamin określa zasady korzystania ze strony i aplikacji oraz kupowania dostępu do audioprzewodnika.</p>'),
 ('2. Co kupujesz', '<p>Kupujesz <b>cyfrowy dostęp do audioprzewodnika po Krakowie</b> w przeglądarce telefonu: mapę z punktami, nagrania audio, opisy, zdjęcia i linię prowadzącą do kolejnych miejsc. Nie jest to rzecz fizyczna ani wycieczka z przewodnikiem na miejscu.</p><p>Po zapłacie dostajesz e-mailem <b>kod dostępu w formacie KRK-XXXX-XXXX</b> i link, który od razu otwiera aplikację. Kod działa <b>14 dni od chwili zakupu</b>. Zakres tras, liczba punktów i dostępne języki nagrań są opisane na stronie <a href="{AUDIO}">sprzedaży</a> w chwili zakupu.</p>'),
 ('3. Wymagania techniczne', '<ul><li>Telefon (lub inne urządzenie) z aktualną przeglądarką, np. Safari albo Chrome.</li><li>Dostęp do internetu (część treści po pobraniu działa też offline).</li><li>Słuchawki lub głośnik.</li><li>Lokalizacja GPS jest opcjonalna: bez niej aplikacja działa, ale nie pokaże, gdzie jesteś.</li></ul>'),
 ('4. Zamówienie i cena', '<ol><li>Na stronie <a href="{AUDIO}">krakroam.pl/audio</a> wybierasz ofertę i wpisujesz swój e-mail.</li><li>Płacisz przez Stripe: BLIK, kartą, Apple Pay lub Google Pay.</li><li>Umowa zostaje zawarta w chwili potwierdzenia płatności. Wtedy wysyłamy e-mail z kodem.</li></ol><p>Ceny są podane w złotych i są cenami końcowymi (nie doliczamy żadnych opłat). Jeśli e-mail nie dotrze w ciągu kilku minut, sprawdź folder spam albo napisz na <a href="mailto:{MAIL}">{MAIL}</a>.</p>'),
 ('5. Zasady korzystania', '<ul><li>Kod jest do Twojego prywatnego użytku. Nie wolno go odsprzedawać ani publikować.</li><li>Nagrania, teksty, zdjęcia własne i wygląd aplikacji są chronione prawem autorskim. Nie wolno ich kopiować ani rozpowszechniać.</li><li>Zabronione jest dostarczanie treści o charakterze bezprawnym oraz próby obejścia zabezpieczeń (np. zgadywanie kodów).</li></ul>'),
 ('6. Bezpieczeństwo w trakcie zwiedzania', '<p>Linia prowadząca i mapa mają charakter pomocniczy. Pozycja GPS może być niedokładna. Podczas zwiedzania uważaj na ruch uliczny i przestrzegaj przepisów. Godziny otwarcia, ceny biletów i dostępność zabytków mogą się zmieniać, a informacje historyczne podajemy według najlepszej wiedzy.</p>'),
 ('7. Reklamacje', '<p>Jeśli coś nie działa tak, jak obiecaliśmy (np. kod nie działa, brakuje nagrań), napisz na <a href="mailto:{MAIL}">{MAIL}</a>. Podaj swój e-mail z zamówienia lub kod i opisz problem. Odpowiemy w ciągu <b>14 dni</b>. Masz prawa wynikające z przepisów o zgodności treści cyfrowych z umową: możemy naprawić problem, a gdy to niemożliwe, obniżyć cenę albo zwrócić pieniądze.</p>'),
 ('8. Prawo odstąpienia i zwroty', '<p>Jako konsument możesz odstąpić od umowy w ciągu <b>14 dni od zakupu</b>, bez podawania przyczyny. Szczegóły i wzór formularza: <a href="{REFUND}">Zwroty i odstąpienie od umowy</a>.</p>'),
 ('9. Dane osobowe', '<p>Zasady przetwarzania danych opisuje <a href="{PRIVACY}">Polityka prywatności i cookies</a>.</p>'),
 ('10. Postanowienia końcowe', '<ul><li>Postanowienia dotyczące konsumentów stosuje się także do osoby fizycznej prowadzącej działalność gospodarczą, która kupuje dostęp do celów niezwiązanych zawodowo z jej działalnością.</li><li>Konsument może skorzystać z pozasądowych sposobów rozwiązywania sporów, np. pomocy miejskiego lub powiatowego rzecznika konsumentów albo Wojewódzkiego Inspektoratu Inspekcji Handlowej.</li><li>Prawem właściwym jest prawo polskie. Nie pozbawia to konsumenta z innego kraju UE ochrony, którą dają mu bezwzględnie obowiązujące przepisy jego kraju.</li><li>Możemy zmienić regulamin z ważnych powodów (np. zmiana prawa). Zmiana nie dotyczy dostępu kupionego wcześniej.</li></ul>'),
]),
'en': ('Terms of Use', 'KrakRoam audio guide terms: buying access, the KRK code, payments, complaints and refunds.', [
 ('1. Who we are', '<p>The KrakRoam shop and app (krakroam.pl, app.krakroam.pl) are run by:</p>{SELLER}<p>These terms cover the use of the website and app and the purchase of access to the audio guide.</p>'),
 ('2. What you buy', '<p>You buy <b>digital access to an audio guide to Krakow</b> in your phone\'s browser: a map with points, audio recordings, descriptions, photos and a guide line to the next places. It is not a physical product or a guided tour in person.</p><p>After payment you receive by email an <b>access code in the format KRK-XXXX-XXXX</b> and a link that opens the app straight away. The code is valid for <b>14 days from purchase</b>. The routes, number of points and recording languages are described on the <a href="{AUDIO}">sales page</a> at the time of purchase.</p>'),
 ('3. Technical requirements', '<ul><li>A phone (or other device) with an up-to-date browser such as Safari or Chrome.</li><li>Internet access (some content also works offline once loaded).</li><li>Headphones or a speaker.</li><li>GPS location is optional: the app works without it but cannot show where you are.</li></ul>'),
 ('4. Ordering and price', '<ol><li>On <a href="{AUDIO}">krakroam.pl/audio</a> you choose the offer and enter your email.</li><li>You pay via Stripe: BLIK, card, Apple Pay or Google Pay.</li><li>The contract is concluded when the payment is confirmed. We then send the email with your code.</li></ol><p>Prices are in Polish złoty (PLN) and are final prices (no extra fees). If the email does not arrive within a few minutes, check your spam folder or write to <a href="mailto:{MAIL}">{MAIL}</a>.</p>'),
 ('5. Rules of use', '<ul><li>The code is for your private use. It may not be resold or published.</li><li>Recordings, texts, our own photos and the app design are protected by copyright and may not be copied or distributed.</li><li>Posting unlawful content and attempts to bypass security (e.g. guessing codes) are prohibited.</li></ul>'),
 ('6. Safety while sightseeing', '<p>The guide line and map are for guidance only. GPS position may be inaccurate. Watch out for traffic and follow local rules. Opening hours, ticket prices and access to sights may change; historical information is given to the best of our knowledge.</p>'),
 ('7. Complaints', '<p>If something does not work as promised (e.g. the code does not work or recordings are missing), write to <a href="mailto:{MAIL}">{MAIL}</a> with your order email or code and a description of the problem. We reply within <b>14 days</b>. You have statutory rights regarding conformity of digital content: we can fix the problem or, if that is not possible, reduce the price or refund you.</p>'),
 ('8. Right of withdrawal and refunds', '<p>As a consumer you may withdraw from the contract within <b>14 days of purchase</b> without giving a reason. Details and model form: <a href="{REFUND}">Refunds and withdrawal</a>.</p>'),
 ('9. Personal data', '<p>How we process data is described in the <a href="{PRIVACY}">Privacy & cookies policy</a>.</p>'),
 ('10. Final provisions', '<ul><li>Consumers may use out-of-court dispute resolution, e.g. a local consumer ombudsman (rzecznik konsumentów) in Poland or the consumer centre in their own EU country.</li><li>Polish law applies. This does not deprive consumers from other EU countries of the protection given by the mandatory laws of their country.</li><li>We may change these terms for important reasons (e.g. a change in the law). Changes do not affect access bought earlier.</li><li>If the translations differ, the Polish version prevails, unless mandatory consumer law says otherwise.</li></ul>'),
]),
'de': ('Allgemeine Geschäftsbedingungen (AGB)', 'AGB des KrakRoam-Audioguides: Kauf des Zugangs, KRK-Code, Zahlung, Reklamation und Widerruf.', [
 ('1. Anbieter', '<p>Shop und App KrakRoam (krakroam.pl, app.krakroam.pl) werden betrieben von:</p>{SELLER}<p>Diese AGB regeln die Nutzung der Website und der App sowie den Kauf des Zugangs zum Audioguide.</p>'),
 ('2. Was Sie kaufen', '<p>Sie kaufen einen <b>digitalen Zugang zu einem Audioguide für Krakau</b> im Browser Ihres Handys: Karte mit Punkten, Audioaufnahmen, Beschreibungen, Fotos und eine Führungslinie zum nächsten Ort. Es ist kein physisches Produkt und keine Führung vor Ort.</p><p>Nach der Zahlung erhalten Sie per E-Mail einen <b>Zugangscode im Format KRK-XXXX-XXXX</b> und einen Link, der die App sofort öffnet. Der Code gilt <b>14 Tage ab dem Kauf</b>. Routen, Anzahl der Punkte und Sprachen der Aufnahmen sind auf der <a href="{AUDIO}">Verkaufsseite</a> zum Zeitpunkt des Kaufs beschrieben.</p>'),
 ('3. Technische Voraussetzungen', '<ul><li>Handy (oder anderes Gerät) mit aktuellem Browser, z. B. Safari oder Chrome.</li><li>Internetzugang (manche Inhalte funktionieren nach dem Laden auch offline).</li><li>Kopfhörer oder Lautsprecher.</li><li>GPS ist freiwillig: Ohne GPS funktioniert die App, zeigt aber Ihren Standort nicht an.</li></ul>'),
 ('4. Bestellung und Preis', '<ol><li>Auf <a href="{AUDIO}">krakroam.pl/audio</a> wählen Sie das Angebot und geben Ihre E-Mail ein.</li><li>Sie bezahlen über Stripe: BLIK, Karte, Apple Pay oder Google Pay.</li><li>Der Vertrag kommt mit der Bestätigung der Zahlung zustande. Dann senden wir die E-Mail mit dem Code.</li></ol><p>Preise in polnischen Złoty (PLN), Endpreise ohne Zusatzkosten. Kommt die E-Mail nicht innerhalb weniger Minuten, prüfen Sie den Spam-Ordner oder schreiben Sie an <a href="mailto:{MAIL}">{MAIL}</a>.</p>'),
 ('5. Nutzungsregeln', '<ul><li>Der Code ist für Ihre private Nutzung. Weiterverkauf und Veröffentlichung sind nicht erlaubt.</li><li>Aufnahmen, Texte, eigene Fotos und das Design der App sind urheberrechtlich geschützt und dürfen nicht kopiert oder verbreitet werden.</li><li>Rechtswidrige Inhalte und Versuche, Sicherungen zu umgehen (z. B. Codes zu erraten), sind verboten.</li></ul>'),
 ('6. Sicherheit unterwegs', '<p>Führungslinie und Karte dienen nur der Orientierung. Die GPS-Position kann ungenau sein. Achten Sie auf den Verkehr und die örtlichen Regeln. Öffnungszeiten, Eintrittspreise und Zugänglichkeit können sich ändern; historische Angaben machen wir nach bestem Wissen.</p>'),
 ('7. Reklamation', '<p>Wenn etwas nicht wie versprochen funktioniert (z. B. Code geht nicht, Aufnahmen fehlen), schreiben Sie an <a href="mailto:{MAIL}">{MAIL}</a> mit Ihrer Bestell-E-Mail oder dem Code und einer kurzen Beschreibung. Wir antworten innerhalb von <b>14 Tagen</b>. Es gelten Ihre gesetzlichen Rechte bei Mängeln digitaler Inhalte: Wir beheben den Fehler oder, wenn das nicht möglich ist, mindern den Preis oder erstatten ihn.</p>'),
 ('8. Widerrufsrecht und Erstattung', '<p>Als Verbraucher können Sie den Vertrag innerhalb von <b>14 Tagen ab dem Kauf</b> ohne Angabe von Gründen widerrufen. Einzelheiten und Muster-Formular: <a href="{REFUND}">Widerruf und Erstattung</a>.</p>'),
 ('9. Personenbezogene Daten', '<p>Die Verarbeitung Ihrer Daten beschreibt die <a href="{PRIVACY}">Datenschutzerklärung</a>.</p>'),
 ('10. Schlussbestimmungen', '<ul><li>Verbraucher können außergerichtliche Streitbeilegung nutzen, z. B. das Europäische Verbraucherzentrum in ihrem Land.</li><li>Es gilt polnisches Recht. Verbrauchern aus anderen EU-Ländern bleibt der Schutz durch zwingende Vorschriften ihres Landes erhalten.</li><li>Wir können die AGB aus wichtigen Gründen ändern (z. B. Gesetzesänderung). Bereits gekaufte Zugänge sind davon nicht betroffen.</li><li>Bei Abweichungen zwischen den Sprachfassungen gilt die polnische Fassung, soweit zwingendes Verbraucherrecht nichts anderes bestimmt.</li></ul>'),
]),
}

PAGES['privacy'] = {
'pl': ('Polityka prywatności i cookies', 'Jakie dane zbiera KrakRoam, po co, komu je przekazujemy i jakie masz prawa (RODO).', [
 ('1. Administrator danych', '<p>Administratorem Twoich danych osobowych jest:</p>{SELLER}<p>We wszystkich sprawach dotyczących danych pisz na <a href="mailto:{MAIL}">{MAIL}</a>.</p>'),
 ('2. Jakie dane i po co', '<ul>'
  '<li><b>Zakup:</b> e-mail, kod dostępu, data, kwota, wybrany język, ewentualnie oznaczenie miejsca, z którego przyszedłeś (kod QR partnera). Cel: zawarcie i wykonanie umowy, wysłanie kodu (art. 6 ust. 1 lit. b RODO), rozliczenia i księgowość (lit. c), obsługa reklamacji i zwrotów oraz naliczanie prowizji partnerom (lit. f, nasz prawnie uzasadniony interes).</li>'
  '<li><b>Płatność:</b> dane karty lub BLIK podajesz bezpośrednio firmie Stripe. My ich nie widzimy, dostajemy tylko informację o płatności.</li>'
  '<li><b>Kontakt:</b> treść wiadomości i e-mail, gdy do nas piszesz (lit. f: odpowiedź na wiadomość).</li>'
  '<li><b>Bezpieczeństwo:</b> adres IP przy wpisywaniu kodu, żeby blokować zgadywanie kodów. Przechowujemy go około godziny (lit. f).</li>'
  '<li><b>Statystyki partnerów:</b> liczba wejść z kodu QR i zakupów, bez danych pozwalających Cię zidentyfikować.</li>'
  '</ul><p>Podanie e-maila jest dobrowolne, ale bez niego nie możemy wysłać kodu.</p>'),
 ('3. Lokalizacja GPS', '<p>Twoja pozycja GPS jest używana <b>tylko w przeglądarce na Twoim telefonie</b>, żeby pokazać Cię na mapie i prowadzić do punktów. Nie zapisujemy jej na naszym serwerze. Gdy włączysz prowadzenie do punktu, przybliżona pozycja startowa jest wysyłana do publicznego serwisu wyznaczania tras pieszych (OSRM: routing.openstreetmap.de, router.project-osrm.org), bez Twoich danych osobowych. Zgodę na lokalizację możesz w każdej chwili wyłączyć w ustawieniach telefonu.</p>'),
 ('4. Komu przekazujemy dane', '<ul>'
  '<li><b>Stripe</b> (Stripe Payments Europe Ltd., Irlandia): obsługa płatności.</li>'
  '<li><b>Resend</b> (Resend, Inc., USA): wysyłka e-maila z kodem.</li>'
  '<li><b>Cloudflare</b> (Cloudflare, Inc., USA): hosting strony i aplikacji, baza zamówień, ochrona przed atakami.</li>'
  '<li><b>Google</b> (Google Ireland Ltd.): czcionki na stronie (Google Fonts) oraz Google Search Console, czyli zbiorcze statystyki wyszukiwania bez danych o konkretnych osobach.</li>'
  '<li><b>Mapy:</b> kafelki map ładują się z OpenStreetMap i Esri (ArcGIS). Te serwisy widzą adres IP Twojego urządzenia, tak jak każda strona, którą otwierasz.</li>'
  '<li>Księgowość i organy państwowe, gdy wymaga tego prawo.</li>'
  '</ul><p>Część tych firm działa w USA. Przekazanie odbywa się na podstawie decyzji Komisji Europejskiej (EU-US Data Privacy Framework) lub standardowych klauzul umownych.</p>'),
 ('5. Jak długo przechowujemy dane', '<ul><li>Dane zamówienia: przez czas wymagany przepisami podatkowymi, zwykle 5 lat od końca roku, w którym był zakup.</li><li>Dane potrzebne do obrony przed roszczeniami: do czasu przedawnienia roszczeń.</li><li>Wiadomości e-mail: do 2 lat od zakończenia sprawy.</li><li>Adres IP przy wpisywaniu kodu: około 1 godziny.</li></ul>'),
 ('6. Twoje prawa', '<p>Masz prawo do: dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przeniesienia danych oraz sprzeciwu wobec przetwarzania opartego na naszym prawnie uzasadnionym interesie. Napisz na <a href="mailto:{MAIL}">{MAIL}</a>. Możesz też złożyć skargę do Prezesa Urzędu Ochrony Danych Osobowych (ul. Stawki 2, 00-193 Warszawa, uodo.gov.pl). Nie podejmujemy wobec Ciebie decyzji w sposób zautomatyzowany ani nie profilujemy Cię.</p>'),
 ('7. Cookies i pamięć telefonu', '<p><b>Nie używamy cookies reklamowych ani analitycznych.</b> Strona i aplikacja zapisują w pamięci przeglądarki (localStorage) tylko to, co jest potrzebne do działania: wybrany język, motyw, ustawienia dźwięku, postęp zwiedzania, Twój kod dostępu i jego ważność, a przez 7 dni oznaczenie partnera z kodu QR. Aplikacja zapisuje też w telefonie pliki (mapy, nagrania), żeby działała szybciej i offline. Te dane nie trafiają do nas; usuniesz je, czyszcząc dane strony w przeglądarce albo wylogowując się w ustawieniach aplikacji.</p><p>Cloudflare może ustawić techniczne cookie chroniące przed botami, a Stripe własne cookies na stronie płatności (do bezpiecznej płatności i ochrony przed oszustwami). Są one niezbędne i nie służą do reklam.</p>'),
 ('8. Zmiany', '<p>Gdy zmienimy sposób przetwarzania danych, zaktualizujemy tę stronę i datę na górze.</p>'),
]),
'en': ('Privacy & cookies policy', 'What data KrakRoam collects, why, who we share it with and your rights under the GDPR.', [
 ('1. Data controller', '<p>The controller of your personal data is:</p>{SELLER}<p>For any data matters write to <a href="mailto:{MAIL}">{MAIL}</a>.</p>'),
 ('2. What data and why', '<ul>'
  '<li><b>Purchase:</b> email, access code, date, amount, chosen language and, if applicable, the place you came from (partner QR code). Purpose: concluding and performing the contract and sending your code (Art. 6(1)(b) GDPR), accounting (Art. 6(1)(c)), handling complaints and refunds and calculating partner commissions (Art. 6(1)(f), our legitimate interest).</li>'
  '<li><b>Payment:</b> you give card or BLIK details directly to Stripe. We never see them; we only receive confirmation of payment.</li>'
  '<li><b>Contact:</b> your email and message when you write to us (Art. 6(1)(f)).</li>'
  '<li><b>Security:</b> your IP address when you enter a code, to block code guessing. Kept for about one hour (Art. 6(1)(f)).</li>'
  '<li><b>Partner statistics:</b> number of visits from a QR code and purchases, without data that identifies you.</li>'
  '</ul><p>Giving your email is voluntary, but without it we cannot send your code.</p>'),
 ('3. GPS location', '<p>Your GPS position is used <b>only in the browser on your phone</b> to show you on the map and guide you to points. We do not store it on our server. When you start guidance to a point, an approximate starting position is sent to a public walking-route service (OSRM: routing.openstreetmap.de, router.project-osrm.org) without any personal data. You can switch off location access at any time in your phone settings.</p>'),
 ('4. Who receives data', '<ul>'
  '<li><b>Stripe</b> (Stripe Payments Europe Ltd., Ireland): payments.</li>'
  '<li><b>Resend</b> (Resend, Inc., USA): sending the email with your code.</li>'
  '<li><b>Cloudflare</b> (Cloudflare, Inc., USA): hosting of the website and app, order database, protection against attacks.</li>'
  '<li><b>Google</b> (Google Ireland Ltd.): fonts (Google Fonts) and Google Search Console, which gives aggregated search statistics with no data about individuals.</li>'
  '<li><b>Maps:</b> map tiles load from OpenStreetMap and Esri (ArcGIS). These services see your device\'s IP address, like any website you open.</li>'
  '<li>Accountants and public authorities where required by law.</li>'
  '</ul><p>Some of these companies are in the USA. Transfers rely on the European Commission\'s adequacy decision (EU-US Data Privacy Framework) or standard contractual clauses.</p>'),
 ('5. How long we keep data', '<ul><li>Order data: as long as tax law requires, usually 5 years from the end of the year of purchase.</li><li>Data needed to defend legal claims: until the claims expire.</li><li>Emails: up to 2 years after the matter is closed.</li><li>IP address when entering a code: about 1 hour.</li></ul>'),
 ('6. Your rights', '<p>You have the right to access, rectify and erase your data, restrict processing, data portability, and to object to processing based on our legitimate interest. Write to <a href="mailto:{MAIL}">{MAIL}</a>. You may also complain to the Polish supervisory authority, Prezes Urzędu Ochrony Danych Osobowych (ul. Stawki 2, 00-193 Warsaw, uodo.gov.pl), or to the authority in your own country. We do not make automated decisions about you or profile you.</p>'),
 ('7. Cookies and phone storage', '<p><b>We do not use advertising or analytics cookies.</b> The website and app store in your browser (localStorage) only what they need to work: chosen language, theme, sound settings, sightseeing progress, your access code and its expiry, and for 7 days the partner mark from a QR code. The app also stores files on your phone (maps, recordings) so it works faster and offline. This data is not sent to us; you can remove it by clearing the site data in your browser or logging out in the app settings.</p><p>Cloudflare may set a technical cookie to protect against bots, and Stripe uses its own cookies on the payment page (for secure payment and fraud prevention). These are strictly necessary and not used for advertising.</p>'),
 ('8. Changes', '<p>If we change how we process data, we will update this page and the date at the top.</p>'),
]),
'de': ('Datenschutzerklärung und Cookies', 'Welche Daten KrakRoam erhebt, wozu, an wen sie gehen und welche Rechte Sie nach der DSGVO haben.', [
 ('1. Verantwortlicher', '<p>Verantwortlicher für Ihre personenbezogenen Daten ist:</p>{SELLER}<p>Bei allen Fragen zum Datenschutz schreiben Sie an <a href="mailto:{MAIL}">{MAIL}</a>.</p>'),
 ('2. Welche Daten und wozu', '<ul>'
  '<li><b>Kauf:</b> E-Mail, Zugangscode, Datum, Betrag, gewählte Sprache und ggf. der Ort, von dem Sie kamen (QR-Code eines Partners). Zweck: Abschluss und Erfüllung des Vertrags, Versand des Codes (Art. 6 Abs. 1 lit. b DSGVO), Buchhaltung (lit. c), Bearbeitung von Reklamationen und Erstattungen sowie Provisionen für Partner (lit. f, berechtigtes Interesse).</li>'
  '<li><b>Zahlung:</b> Karten- oder BLIK-Daten geben Sie direkt bei Stripe ein. Wir sehen sie nicht, wir erhalten nur die Zahlungsbestätigung.</li>'
  '<li><b>Kontakt:</b> Ihre E-Mail und Nachricht, wenn Sie uns schreiben (lit. f).</li>'
  '<li><b>Sicherheit:</b> Ihre IP-Adresse bei der Code-Eingabe, um das Erraten von Codes zu verhindern. Speicherung ca. eine Stunde (lit. f).</li>'
  '<li><b>Partnerstatistik:</b> Anzahl der Aufrufe über QR-Codes und der Käufe, ohne Daten, die Sie identifizieren.</li>'
  '</ul><p>Die Angabe der E-Mail ist freiwillig, ohne sie können wir den Code aber nicht senden.</p>'),
 ('3. GPS-Standort', '<p>Ihr GPS-Standort wird <b>nur im Browser auf Ihrem Handy</b> verwendet, um Sie auf der Karte zu zeigen und zu den Punkten zu führen. Wir speichern ihn nicht auf unserem Server. Wenn Sie die Führung zu einem Punkt starten, wird eine ungefähre Startposition ohne personenbezogene Daten an einen öffentlichen Fußwege-Routingdienst gesendet (OSRM: routing.openstreetmap.de, router.project-osrm.org). Den Standortzugriff können Sie jederzeit in den Einstellungen Ihres Handys abschalten.</p>'),
 ('4. Empfänger', '<ul>'
  '<li><b>Stripe</b> (Stripe Payments Europe Ltd., Irland): Zahlungsabwicklung.</li>'
  '<li><b>Resend</b> (Resend, Inc., USA): Versand der E-Mail mit dem Code.</li>'
  '<li><b>Cloudflare</b> (Cloudflare, Inc., USA): Hosting von Website und App, Bestelldatenbank, Schutz vor Angriffen.</li>'
  '<li><b>Google</b> (Google Ireland Ltd.): Schriftarten (Google Fonts) und Google Search Console mit zusammengefassten Suchstatistiken ohne Daten zu einzelnen Personen.</li>'
  '<li><b>Karten:</b> Kartenkacheln werden von OpenStreetMap und Esri (ArcGIS) geladen. Diese Dienste sehen die IP-Adresse Ihres Geräts, wie jede Website, die Sie öffnen.</li>'
  '<li>Buchhaltung und Behörden, wenn das Gesetz es verlangt.</li>'
  '</ul><p>Einige dieser Unternehmen sitzen in den USA. Die Übermittlung erfolgt auf Grundlage des Angemessenheitsbeschlusses der EU-Kommission (EU-US Data Privacy Framework) oder von Standardvertragsklauseln.</p>'),
 ('5. Speicherdauer', '<ul><li>Bestelldaten: so lange, wie es das Steuerrecht verlangt, in der Regel 5 Jahre ab Ende des Kaufjahres.</li><li>Daten zur Abwehr von Ansprüchen: bis zu deren Verjährung.</li><li>E-Mails: bis zu 2 Jahre nach Abschluss der Sache.</li><li>IP-Adresse bei der Code-Eingabe: ca. 1 Stunde.</li></ul>'),
 ('6. Ihre Rechte', '<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit sowie Widerspruch gegen eine Verarbeitung auf Grundlage unseres berechtigten Interesses. Schreiben Sie an <a href="mailto:{MAIL}">{MAIL}</a>. Sie können sich auch bei der polnischen Aufsichtsbehörde, Prezes Urzędu Ochrony Danych Osobowych (ul. Stawki 2, 00-193 Warschau, uodo.gov.pl), oder bei der Aufsichtsbehörde Ihres Landes beschweren. Wir treffen keine automatisierten Entscheidungen und erstellen kein Profil von Ihnen.</p>'),
 ('7. Cookies und Speicher im Handy', '<p><b>Wir verwenden keine Werbe- oder Analyse-Cookies.</b> Website und App speichern im Browser (localStorage) nur, was für den Betrieb nötig ist: Sprache, Design, Toneinstellungen, Besichtigungsfortschritt, Ihren Zugangscode mit Ablaufdatum und für 7 Tage die Partnerkennung aus einem QR-Code. Die App speichert außerdem Dateien (Karten, Aufnahmen) auf dem Handy, damit sie schneller und offline funktioniert. Diese Daten gehen nicht an uns; Sie löschen sie, indem Sie die Websitedaten im Browser löschen oder sich in den App-Einstellungen abmelden.</p><p>Cloudflare kann ein technisches Cookie zum Schutz vor Bots setzen, und Stripe verwendet auf der Zahlungsseite eigene Cookies (sichere Zahlung, Betrugsschutz). Diese sind unbedingt erforderlich und dienen nicht der Werbung.</p>'),
 ('8. Änderungen', '<p>Wenn wir die Verarbeitung ändern, aktualisieren wir diese Seite und das Datum oben.</p>'),
]),
}

PAGES['refund'] = {
'pl': ('Zwroty i odstąpienie od umowy', 'Jak odstąpić od umowy i dostać zwrot pieniędzy za audioprzewodnik KrakRoam.', [
 ('Masz 14 dni na zwrot', '<p>Jako konsument możesz odstąpić od umowy <b>w ciągu 14 dni od dnia zakupu</b>, bez podawania przyczyny. Wystarczy, że w tym czasie wyślesz nam oświadczenie, np. e-mail na <a href="mailto:{MAIL}">{MAIL}</a> z tytułem „Odstąpienie od umowy”. Podaj e-mail użyty przy zakupie lub swój kod KRK.</p>'),
 ('Jak oddajemy pieniądze', '<ul><li>Zwracamy <b>całą zapłaconą kwotę</b> najpóźniej w ciągu 14 dni od otrzymania Twojej wiadomości.</li><li>Pieniądze wracają tą samą metodą, którą płaciłeś (karta, BLIK, Apple Pay, Google Pay), przez system płatności Stripe. Bank może potrzebować kilku dni, żeby pokazać zwrot na koncie.</li><li>Po zwrocie kod dostępu przestaje działać.</li></ul>'),
 ('Coś nie działa?', '<p>Jeśli audioprzewodnik nie działa tak, jak opisaliśmy, możesz też złożyć reklamację (zasady w <a href="{TERMS}">Regulaminie</a>, pkt 7). Po prostu napisz, a postaramy się szybko pomóc.</p>'),
 ('Kontakt', '{SELLER}'),
 ('Wzór formularza odstąpienia od umowy', '<p class="small">(formularz należy wypełnić i odesłać tylko w przypadku chęci odstąpienia od umowy; możesz też napisać zwykłego e-maila)</p><div class="box form">Adresat: {SELLER_LINE}, e-mail: {MAIL}<br><br>Ja/My(*) niniejszym informuję/informujemy(*) o moim/naszym odstąpieniu od umowy o dostarczanie treści cyfrowych: dostęp do audioprzewodnika KrakRoam.<br>Data zawarcia umowy: …………<br>Imię i nazwisko konsumenta(-ów): …………<br>Adres e-mail użyty przy zakupie / kod dostępu: …………<br>Podpis konsumenta(-ów) (tylko jeżeli formularz jest przesyłany w wersji papierowej): …………<br>Data: …………<br><br>(*) Niepotrzebne skreślić.</div>'),
]),
'en': ('Refunds and right of withdrawal', 'How to withdraw from the contract and get a refund for the KrakRoam audio guide.', [
 ('You have 14 days', '<p>As a consumer you can withdraw from the contract <b>within 14 days of the day of purchase</b>, without giving any reason. Just send us a statement within that time, e.g. an email to <a href="mailto:{MAIL}">{MAIL}</a> with the subject "Withdrawal". Include the email used for the purchase or your KRK code.</p>'),
 ('How we refund', '<ul><li>We refund <b>the full amount paid</b> no later than 14 days after receiving your message.</li><li>The money goes back to the payment method you used (card, BLIK, Apple Pay, Google Pay) via Stripe. Your bank may need a few days to show it.</li><li>After the refund the access code stops working.</li></ul>'),
 ('Something not working?', '<p>If the audio guide does not work as described, you can also file a complaint (see the <a href="{TERMS}">Terms of Use</a>, section 7). Just write to us and we will help quickly.</p>'),
 ('Contact', '{SELLER}'),
 ('Model withdrawal form', '<p class="small">(complete and return this form only if you wish to withdraw from the contract; a normal email is also fine)</p><div class="box form">To: {SELLER_LINE}, email: {MAIL}<br><br>I/We(*) hereby give notice that I/We(*) withdraw from my/our(*) contract for the supply of digital content: access to the KrakRoam audio guide.<br>Concluded on: …………<br>Name of consumer(s): …………<br>Email used for the purchase / access code: …………<br>Signature of consumer(s) (only if this form is sent on paper): …………<br>Date: …………<br><br>(*) Delete as appropriate.</div>'),
]),
'de': ('Widerrufsbelehrung und Erstattung', 'So widerrufen Sie den Vertrag und erhalten eine Erstattung für den KrakRoam-Audioguide.', [
 ('Sie haben 14 Tage Zeit', '<p>Als Verbraucher können Sie den Vertrag <b>innerhalb von 14 Tagen ab dem Kauftag</b> ohne Angabe von Gründen widerrufen. Senden Sie uns innerhalb dieser Frist eine Erklärung, z. B. eine E-Mail an <a href="mailto:{MAIL}">{MAIL}</a> mit dem Betreff „Widerruf“. Geben Sie die beim Kauf verwendete E-Mail oder Ihren KRK-Code an.</p>'),
 ('So erstatten wir', '<ul><li>Wir erstatten <b>den vollen Betrag</b> spätestens 14 Tage nach Eingang Ihrer Nachricht.</li><li>Das Geld geht über Stripe auf dieselbe Zahlungsart zurück (Karte, BLIK, Apple Pay, Google Pay). Ihre Bank braucht eventuell einige Tage.</li><li>Nach der Erstattung funktioniert der Zugangscode nicht mehr.</li></ul>'),
 ('Funktioniert etwas nicht?', '<p>Wenn der Audioguide nicht wie beschrieben funktioniert, können Sie auch reklamieren (siehe <a href="{TERMS}">AGB</a>, Punkt 7). Schreiben Sie uns einfach, wir helfen schnell.</p>'),
 ('Kontakt', '{SELLER}'),
 ('Muster-Widerrufsformular', '<p class="small">(Wenn Sie den Vertrag widerrufen wollen, füllen Sie dieses Formular aus und senden Sie es zurück; eine normale E-Mail genügt ebenfalls.)</p><div class="box form">An: {SELLER_LINE}, E-Mail: {MAIL}<br><br>Hiermit widerrufe(n) ich/wir(*) den von mir/uns(*) abgeschlossenen Vertrag über die Bereitstellung digitaler Inhalte: Zugang zum KrakRoam-Audioguide.<br>Abgeschlossen am: …………<br>Name des/der Verbraucher(s): …………<br>Beim Kauf verwendete E-Mail / Zugangscode: …………<br>Unterschrift des/der Verbraucher(s) (nur bei Mitteilung auf Papier): …………<br>Datum: …………<br><br>(*) Unzutreffendes streichen.</div>'),
]),
}

UPDATED = {'pl': 'Obowiązuje od', 'en': 'Effective from', 'de': 'Gültig ab'}

EXTRA_CSS = """
.legal-art h1{font-size:clamp(28px,6vw,40px)}
.legal-art .meta{margin-top:10px}
.legal-art .body h2{font-size:clamp(20px,4vw,24px);margin-top:30px}
.legal-art .body p,.legal-art .body li{font-size:16px;line-height:1.6}
.legal-art .body ul,.legal-art .body ol{margin-top:12px;padding-left:22px}
.legal-art .body li{margin:6px 0}
.legal-art .body a{color:var(--gold-deep);font-weight:600;text-underline-offset:3px}
.legal-art .box{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin-top:12px;font-size:15.5px;line-height:1.6}
.legal-art .form{font-size:14.5px}
.legal-art .small{font-size:14px;color:var(--ink-dim)}
.legal-art mark{background:#ffe9a8;color:#5a4300;padding:0 4px;border-radius:4px;font-weight:600}
.legal-art .other{display:flex;flex-wrap:wrap;gap:8px;margin-top:34px}
.legal-art .other a{background:#fff;border:1px solid var(--line);border-radius:999px;padding:8px 14px;font-size:14px;font-weight:600;text-decoration:none}
"""

def page(kind, lang):
    title, desc, sections = PAGES[kind][lang]
    alts = LEGAL[kind]
    canon = alts[lang]
    seller_line = firma(lang, 'name') + ('' if FIRMA['name'] == 'KrakRoam' else ' (KrakRoam)') + (', ' + firma(lang, 'address') if FIRMA['address'] != '' else '')
    rep = {'{SELLER}': seller_block(lang), '{SELLER_LINE}': seller_line, '{MAIL}': MAIL,
           '{TERMS}': LEGAL['terms'][lang], '{PRIVACY}': LEGAL['privacy'][lang], '{REFUND}': LEGAL['refund'][lang],
           '{AUDIO}': '/audio?lang=' + lang}
    def fill(s):
        for k, v in rep.items():
            s = s.replace(k, v)
        return s
    body = ''.join('<h2>%s</h2>\n%s\n' % (esc(h), fill(c)) for h, c in sections)
    other = ''.join('<a href="%s">%s</a>' % (LEGAL[k][lang], LEGAL_LABEL[lang][k]) for k in LEGAL if k != kind)
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': SITE + canon, 'inLanguage': lang,
          'publisher': {'@type': 'Organization', 'name': 'KrakRoam', 'url': SITE + '/'}}
    html = bp.head(lang, title + ' – KrakRoam', desc, canon, alts, '/icon-512.png', 'website', ld)
    html = html.replace('</style>', EXTRA_CSS + '</style>', 1)
    html += bp.header(lang, alts)
    html += f'''<main class="art legal-art">
<h1>{esc(title)}</h1>
<div class="meta"><span>{UPDATED[lang]}: <b>{DATE[lang]}</b></span></div>
<div class="body">
{body}</div>
<nav class="other">{other}</nav>
</main>
'''
    html += bp.footer(lang)
    return html

if __name__ == '__main__':
    for kind in LEGAL:
        for lang in LANGS:
            bp.write(LEGAL[kind][lang].strip('/') + '/index.html', page(kind, lang))
    bp.write('sitemap.xml', bp.sitemap())
