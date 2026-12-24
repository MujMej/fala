"""Automatski test sajta fala: pokreće sajt lokalno i prolazi kroz njega kao kupac.
Pokretanje: python3 test_sajt.py"""
import json, http.server, threading, functools, urllib.parse, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
    type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}/index.html"

results = []
def check(name, ok, info=""):
    results.append((name, bool(ok), info))

def msg_of(pg):
    href = pg.get_attribute("#send", "href")
    return urllib.parse.unquote(href.split("text=", 1)[1]) if "text=" in href else ""

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    errors, bad = [], []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "fonts.g" not in m.text and "ERR_TUNNEL" not in m.text and "ERR_" not in m.text else None)
    pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 and "127.0.0.1" in r.url else None)
    pg.goto(URL); pg.wait_for_load_state("networkidle")

    # 1. učitavanje
    check("Stranica se učitava bez JavaScript grešaka", not errors, "; ".join(errors[:3]))
    check("Korpa je zatvorena pri učitavanju", not pg.is_visible("#drawer"))
    check("Naslovna objašnjava šta je fala.ba", pg.is_visible("#sta-je") and "virtuelni granap" in pg.inner_text("#sta-je") and "Aleksićima" in pg.inner_text("#sta-je"))

    # 2. sve slike postoje
    pg.goto(URL + "#granap"); pg.wait_for_timeout(200)
    for t in ["all", "njega", "bossonoga", "zumra", "iznutra"]:
        pg.click(f'[data-tab="{t}"]'); pg.wait_for_timeout(150)
    pg.click('[data-tab="all"]')
    for pgname in ["kreativno", "nura", "bilje", "imanje", "saradnja", "kontakt"]:
        pg.goto(URL + "#" + pgname); pg.wait_for_timeout(150)
    pg.goto(URL + "#granap"); pg.wait_for_timeout(150)
    pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading='eager')")
    pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
    broken = pg.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'))")
    check("Sve slike proizvoda se učitavaju", not broken and not bad, ", ".join((broken + bad)[:5]))

    # 3. stranice, linije i kartice
    pg.goto(URL); pg.wait_for_timeout(200)
    check("Početna sakriva granap", not pg.is_visible("#granap") and pg.is_visible("#linije"))
    pg.click('nav a[href="#kreativno"]'); pg.wait_for_timeout(200)
    check("Meni otvara stranicu Kreativno", pg.is_visible("#kreativno") and not pg.is_visible("#linije")
          and pg.locator("#grid-kreativno .card").count() >= 6)
    check("Kreativno: mujmej.art, @mujmej za slike, @myjmej za imanje, YouTube Fala ti",
          pg.locator('#kreativno a[href="https://www.instagram.com/mujmej"]').count() == 1
          and pg.locator('#kreativno a[href="https://www.instagram.com/myjmej"]').count() == 1
          and "Fala ti" in pg.inner_text("#kreativno") and "Šumski" not in pg.content())
    check("Kreativno ima mujmej.art i radionice", pg.locator('#kreativno a[href="https://mujmej.art"]').count() == 1
          and "art radionica" in urllib.parse.unquote(pg.get_attribute("#workshopAsk", "href")))
    kt = pg.inner_text("#kreativno") + pg.inner_text("#radionice")
    check("Kreativno: art radionice (bez škole slikanja), daske i šivene kese, bez pletiva",
          "Art radionice na imanju" in kt and "Škola slikanja" not in pg.content() and "turšij" in kt
          and pg.locator('#grid-kreativno .card[data-id="x-daska"]').count() == 1 and pg.locator('#grid-kreativno .card[data-id="x-kesa"]').count() == 1
          and pg.locator('#grid-kreativno .card[data-id="x-priglavke"]').count() == 0)
    pg.goto(URL + "#pocetna"); pg.wait_for_timeout(150)
    check("Meni: Granap, Bilje, Kreativno, Imanje (bez Nure i Saradnje)", pg.locator('nav a[href="#nura"]').count() == 0 and pg.locator('nav a[href="#saradnja"]').count() == 0)
    pg.click('#saradnja-link a[href="#saradnja"]'); pg.wait_for_timeout(200)
    check("Saradnja se otvara s naslovne", pg.is_visible("#saradnja"))
    check("Saradnja: slavlja umjesto krštenja", "krštenj" not in pg.content().lower() and "slavlja" in pg.inner_text("#saradnja"))
    check("Saradnja nema apoteke i ima fizička i pravna lica", "potek" not in pg.inner_text("#saradnja").lower() and "fizička lica" in pg.inner_text("#saradnja").lower() and "pravna lica" in pg.inner_text("#saradnja").lower())
    pg.locator("#b-send").click(no_wait_after=True); pg.wait_for_timeout(150)
    check("Fizičko lice mora upisati ime", pg.is_visible("#b-err") and "ime" in pg.inner_text("#b-err").lower())
    pg.check('input[name="b-tip"][value="pravno"]'); pg.wait_for_timeout(100)
    pg.locator("#b-send").click(no_wait_after=True); pg.wait_for_timeout(150)
    check("Pravno lice mora upisati naziv firme", "firme" in pg.inner_text("#b-err") and pg.is_visible("#b-ime"))
    pg.fill("#b-firma", "Hotel Test"); pg.fill("#b-kontakt", "051 000 000"); pg.select_option("#b-proizvod", "Macerati i ulja")
    pg.select_option("#b-vrsta", "Hotel, apartmani, spa"); pg.fill("#b-kolicina", "40 poklona do juna")
    bm = urllib.parse.unquote(pg.get_attribute("#b-send", "href"))
    check("Upit za saradnju ide na WhatsApp sa svim podacima", "Pravno lice: Hotel Test" in bm and "40 poklona do juna" in bm and "Macerati i ulja" in bm and "Hotel, apartmani" in bm)
    pg.goto(URL); pg.wait_for_timeout(200)
    pg.click('[data-line="bossonoga"]'); pg.wait_for_timeout(200)
    groups = pg.eval_on_selector_all("#grid .gh h4", "e => e.map(x => x.textContent)")
    check("Klik na Bossonoga liniju pokazuje samo stopala", groups == ["Kuglice za stopala", "Soli za stopala"], str(groups))
    pg.click('[data-tab="njega"]'); pg.wait_for_timeout(200)
    groups = pg.eval_on_selector_all("#grid .gh h4", "e => e.map(x => x.textContent)")
    check("fala izvana ima pilinge, balzame, bathbombs i parfeme",
          all(g in groups for g in ["Pilinzi", "Balzami", "Bathbombs", "Čvrsti parfemi"]), str(groups))
    check("fala izvana obuhvata i Zumru i Bossonogu", all(g in groups for g in ["Macerati", "Njega kose", "Kuglice za stopala"]), str(groups))
    pg.goto(URL + "#imanje"); pg.wait_for_timeout(300)
    check("Usvoji stablo je na Imanju", pg.locator("#usvoji").is_visible() and pg.locator("#iu-vocka option").count() >= 5)
    pg.fill("#iu-ime", "Test"); pg.wait_for_timeout(100)
    check("Usvoji stablo šalje voćku i ime", "Ime%20na%20plo%C4%8Dici%3A%20Test" in pg.get_attribute("#iu-send", "href"))
    pg.goto(URL + "#granap"); pg.wait_for_timeout(300)
    pg.click('[data-tab="njega"]'); pg.wait_for_timeout(200)
    pg.click('[data-tab="zumra"]'); pg.wait_for_timeout(200)
    gz = pg.eval_on_selector_all("#grid .gh h4", "e => e.map(x => x.textContent)")
    check("Zumra je posebna linija s maceratima i njegom kose", gz == ["Macerati", "Njega kose"], str(gz))
    pg.click('[data-tab="njega"]'); pg.wait_for_timeout(200)
    check("Nema komercijalnog pilinga ni 'po mom receptu'", pg.locator('.card[data-id="scrub-commercial"]').count() == 0
          and "po mom receptu" not in pg.content())
    check("Patkica: figurica svijetli u mraku + upozorenje 3 godine",
          "svijetli u mraku" in pg.inner_text('.card[data-id="kids-duckbomb-single"]') and "3 godine" in pg.inner_text('.card[data-id="kids-duckbomb-single"]'))
    pg.click('[data-tab="iznutra"]'); pg.wait_for_timeout(200)
    gi = pg.eval_on_selector_all("#grid .gh h4", "e => e.map(x => x.textContent)")
    soon = pg.inner_text("#grid .soonbox") if pg.locator("#grid .soonbox").count() else ""
    check("fala iznutra: čajevi i med u pripremi, bez saune, voća i tikve",
          all(w in soon for w in ["Čajne mješavine", "Med s orašastim"]) and not any(w in soon for w in ["saun", "Sušeno voće", "tikve"]), soon[:120])
    check("Proizvodi u pripremi su u kompaktnoj listi s dugmetom", pg.locator('#grid .soonbox').count() == 1
          and "Čajne mješavine" in pg.inner_text('#grid .soonbox') and pg.locator('.card[data-id="i-caj"]').count() == 0)
    pg.click('[data-tab="njega"]'); pg.wait_for_timeout(200)
    sast = pg.locator(".sastav").count()
    check("Proizvodi imaju sastav na klik", sast >= 10, f"{sast} proizvoda sa sastavom")

    # 4. dodavanje u korpu
    card = pg.locator('.card[data-id="scrub-paculi-zalfija"]')
    card.locator("[data-size]").select_option("1")          # 350 g
    card.locator("[data-add]").click(); card.locator("[data-add]").click()
    pg.click("#openCart")
    check("Korpa broji 2 komada", pg.inner_text("#count") == "2")
    check("Cijena 2 × piling 350 g = 50 KM", pg.inner_text("#s-items") == "50 KM", pg.inner_text("#s-items"))

    # 5. poštarina i pakovanje
    pg.select_option("#f-ship", "post"); pg.select_option("#f-pay", "cod")
    check("Pošta pouzećem dodaje 10 KM", pg.inner_text("#s-total") == "60 KM", pg.inner_text("#s-total"))
    pg.select_option("#f-pay", "bank")
    check("Pošta uz uplatu dodaje 8 KM", pg.inner_text("#s-total") == "58 KM", pg.inner_text("#s-total"))
    pg.select_option("#f-gift", "5")
    check("Poklon pakovanje s karticom dodaje 5 KM", pg.inner_text("#s-total") == "63 KM", pg.inner_text("#s-total"))

    # 6. provjera forme
    pg.click("#send", modifiers=[]) if False else None
    pg.evaluate("document.getElementById('send').target=''")   # da test ne otvara novi tab
    pg.locator("#send").click(no_wait_after=True); pg.wait_for_timeout(150)
    check("Bez imena javlja grešku", "ime" in pg.inner_text("#err").lower(), pg.inner_text("#err"))
    pg.fill("#f-name", "Test Kupac"); pg.fill("#f-phone", "061 000 000")
    pg.locator("#send").click(no_wait_after=True); pg.wait_for_timeout(150)
    check("Za poštu bez adrese javlja grešku", "adresu" in pg.inner_text("#err"), pg.inner_text("#err"))
    pg.fill("#f-addr", "Ulica 1"); pg.fill("#f-city", "Banja Luka"); pg.fill("#f-note", "Za mamu")
    check("Dok kupac kuca, link ne sadrži lične podatke", "Test" not in (pg.get_attribute("#send", "href") or ""), pg.get_attribute("#send", "href"))
    pg.evaluate("document.getElementById('send').addEventListener('click', e => e.preventDefault())")
    pg.locator("#send").click(no_wait_after=True); pg.wait_for_timeout(150)
    m = msg_of(pg)
    check("WhatsApp poruka ima proizvod, količinu i ukupno",
          "2 × Piling: pačuli i žalfija, 350 g = 50 KM" in m and "Ukupno: 63 KM" in m and "Za mamu" in m, m.replace("\n", " | ")[:160])
    check("Poruka ima broj narudžbe i zbir proizvoda", "*Narudžba F-" in m and "Proizvodi: 50 KM" in m, m[:80])
    with pg.expect_download() as dl: pg.click("#slika")
    check("Dugme 'Slika narudžbe' pravi sliku", dl.value.suggested_filename == "fala-narudzba.png")
    check("Poruka ide na WhatsApp broj iz podešavanja", pg.get_attribute("#send", "href").startswith("https://wa.me/387"))

    # 7. količina na nulu briše stavku
    pg.click('[data-q="0"][data-d="-1"]'); pg.click('[data-q="0"][data-d="-1"]')
    check("Smanjenje na 0 briše proizvod iz korpe", pg.inner_text("#count") == "0")
    check("Prazna korpa: ukupno 0 KM i bez dostave i pakovanja", pg.inner_text("#s-total") == "0 KM" and pg.inner_text("#s-extra") == "0 KM", pg.inner_text("#s-total") + " / " + pg.inner_text("#s-extra"))
    pg.locator("#send").click(no_wait_after=True, force=True); pg.wait_for_timeout(150)
    check("Prazna korpa se ne može naručiti", "prazna" in pg.inner_text("#err").lower(), pg.inner_text("#err"))
    pg.click("#closeCart")

    # 8. pokušaj podmetanja lažne cijene i koda kroz preglednik
    pg.evaluate("""localStorage.setItem('fala-korpa', JSON.stringify([
      {id:'scrub-citrus', variant:'Citrus', size:'350 g', qty:3, price:0, name:'<img src=x onerror=alert(1)>'},
      {id:'nepostoji', qty:1, price:-100},
      {id:'acc-washcloth', qty:1000}
    ]))""")
    dialogs = []; pg.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    pg.reload(); pg.wait_for_load_state("networkidle"); pg.click("#openCart"); pg.wait_for_timeout(200)
    check("Izmijenjena cijena se ignoriše (3 × 25 + 99 × 5 = 570 KM)", pg.inner_text("#s-items") == "570 KM", pg.inner_text("#s-items"))
    check("Nepostojeći proizvod se izbacuje iz korpe", pg.locator(".item").count() == 2)
    check("Podmetnuti kod se ne izvršava", not dialogs and pg.locator(".item img[src='x']").count() == 0)
    pg.evaluate("localStorage.clear()")

    # 9. dugmad "Pitaj" nose izabranu varijantu
    pg.goto(URL + "#granap"); pg.reload(); pg.click('[data-tab="zumra"]')
    mc = pg.locator('.card[data-id="macerat-po-mjeri"]')
    mc.locator("[data-variant]").select_option("Lavanda i kamilica"); mc.locator("[data-size]").select_option("1")
    check("Macerat po mjeri: 10 ml roll-on košta 5 KM", mc.locator("[data-price]").inner_text() == "5 KM", mc.locator("[data-price]").inner_text())

    # 9b. pomoćnica i izgled
    pg.goto(URL + "#pocetna"); pg.wait_for_timeout(150)
    pg.fill("#heroQ", "poklon za rođendan, žena, ruža"); pg.press("#heroQ", "Enter"); pg.wait_for_timeout(200)
    sets = pg.eval_on_selector_all("#helperOut .idea h4", "e => e.map(x => x.textContent)")
    check("Pomoćnica za 'poklon, žena, ruža' predlaže Ruža set", pg.is_visible("#helper") and "Ruža ritual" in sets, str(sets))
    v = pg.eval_on_selector_all('#helperOut .card[data-id="bb-bathbomb-50g"] [data-variant]', "e => e.map(x => x.value)")
    check("Pomoćnica bira miris ruže na bathbombu", v == ["Ruža + Hibiskus + Šipak"], str(v))
    pg.fill("#helperQ", "poklon za novu godinu"); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
    check("Pomoćnica pita za koga je i budžet", pg.locator('#helperOut [data-more="za ženu"]').count() == 1 and pg.locator('#helperOut [data-more="do 40 KM"]').count() == 1)
    pg.locator('#helperOut [data-more="do 20 KM"]').click(); pg.wait_for_timeout(150)
    tots = pg.eval_on_selector_all("#helperOut .idea .tot", "e => e.map(x => parseInt(x.textContent))")
    check("Setovi poštuju budžet od 20 KM", len(tots) > 0 and max(tots) <= 20, str(tots))
    pg.fill("#helperQ", "poklon za rođendan, žena, ruža"); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
    pg.locator('#helperOut [data-more="do 20 KM"]').click(); pg.wait_for_timeout(150)
    t20 = pg.eval_on_selector_all("#helperOut .idea .tot", "e => e.map(x => parseInt(x.textContent))")
    pg.locator('#helperOut [data-more="do 60 KM"]').click(); pg.wait_for_timeout(150)
    t60 = pg.eval_on_selector_all("#helperOut .idea .tot", "e => e.map(x => parseInt(x.textContent))")
    check("Veći budžet daje veća pakovanja (60 KM > 20 KM)", t20 and t60 and max(t60) > max(t20) and max(t60) <= 60, f"{t20} {t60}")
    pg.fill("#helperQ", "imam 25 maraka ali hoću više proizvoda"); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
    first = pg.eval_on_selector_all("#helperOut .idea", "e => e.length ? [e[0].querySelector('h4').textContent, e[0].querySelectorAll('li').length, parseInt(e[0].querySelector('.tot').textContent)] : []")
    check("'Više proizvoda za 25 KM' daje najviše stvari u budžetu", first and first[0].startswith("Što više") and first[1] >= 5 and first[2] <= 25, str(first))
    pg.fill("#helperQ", "češalj za kosu"); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
    check("Za kosu pita kakva je kosa", pg.locator('#helperOut [data-more="perut, osjetljivo vlasište"]').count() == 1)
    pg.locator('#helperOut [data-more="perut, osjetljivo vlasište"]').click(); pg.wait_for_timeout(150)
    hv = pg.eval_on_selector_all('#helperOut .card[data-id="kosa-cesalj"] [data-variant]', "e => e.map(x => x.value)")
    check("Za perut predlaže Nježno vlasište u češlju", hv and hv[0].startswith("Nježno vlasište"), str(hv))
    pg.fill("#helperQ", "ulje za masažu, bole me leđa"); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
    mv = pg.eval_on_selector_all('#helperOut .card[data-id="macerat-po-mjeri"] [data-variant]', "e => e.map(x => x.value)")
    check("Za leđa predlaže kantarion i ružmarin", mv == ["Kantarion i ružmarin"], str(mv))
    pg.fill("#helperQ", "piling"); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
    check("Uz piling nudi washcloth", "Washcloth" in (pg.inner_text("#helperOut .pair") if pg.locator("#helperOut .pair").count() else ""))
    pg.fill("#helperQ", "slike"); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
    check("Pomoćnica za slike vodi na mujmej.art", pg.locator('#helperOut .say a[href="https://mujmej.art"]').count() == 1)
    def say(q):
        pg.fill("#helperQ", q); pg.press("#helperQ", "Enter"); pg.wait_for_timeout(150)
        return pg.inner_html("#helperOut .say")
    check("Pomoćnica: usvoji stablo, radionice, pletivo, višak, biljka",
          'href="#usvoji"' in say("usvoji stablo") and 'href="#radionice"' in say("radionice za djecu") and 'href="#radionice"' in say("radionica batika")
          and 'href="#nura"' in say("pletene priglavke") and "nema viška" in say("ima li viška luka")
          and 'href="#biljka-kantarion"' in say("kantarion"))
    pg.keyboard.press("Escape")
    before = pg.evaluate("getComputedStyle(document.body).backgroundColor")
    pg.click("#mood"); pg.wait_for_timeout(100)
    after = pg.evaluate("getComputedStyle(document.body).backgroundColor")
    check("Dugme mijenja izgled Lila ↔ Noć", before != after and pg.inner_text("#moodLbl") in ("Lila", "Noć"), before + " → " + after)
    pg.click("#mood"); pg.wait_for_timeout(100)

    # 9c. granap i bilje
    pg.goto(URL + "#prodavnica"); pg.wait_for_timeout(150)
    check("Stari link #prodavnica otvara Granap", pg.is_visible("#granap") and "Granap" in pg.inner_text("#granap h2"))
    pg.goto(URL + "#bilje"); pg.wait_for_timeout(150)
    check("Stranica Bilje ima 22 biljke s ilustracijom, pravila i konkurs", pg.locator("#herbs .plant img.bg").count() == 22 and pg.is_visible(".rules") and pg.is_visible("#konkursAsk"))
    rub = pg.inner_text(".authors")
    check("Rubrike: Pčelarstvo umjesto Dnevnika imanja", "Pčelarstvo" in rub and "Dnevnik imanja" not in rub)
    pg.click('#herbs [data-plant="visnja"]'); pg.wait_for_timeout(250)
    d = pg.inner_text("#pdetail") if pg.is_visible("#pdetail") else ""
    check("Klik na višnju otvara sve o biljci", all(w in d.lower() for w in ["izgled i prepoznavanje", "sadnja", "uzgoj i njega", "berba", "prerada", "oprez", "lamovit"])
          and "biljka-visnja" in pg.url and pg.locator("#pdetail figure img").count() == 1)
    pg.click("#ad-send"); pg.wait_for_timeout(100)
    err = pg.is_visible("#ad-err")
    pg.fill("#ad-ime", "Ana i Kenan"); pg.check('input[name="ad-nacin"][value="posadi"]'); pg.select_option("#ad-sorta", "Keleris")
    href = urllib.parse.unquote(pg.get_attribute("#ad-send", "href"))
    check("Usvoji stablo: traži ime i šalje voćku, sortu i način", err and "Ime na pločici: Ana i Kenan" in href and "Višnja (Keleris)" in href and "samo posadi" in href)
    pg.goto(URL + "#biljka-lavanda"); pg.wait_for_timeout(200)
    check("Bilje (lavanda) ima galeriju sadnje, bez usvajanja", pg.is_visible(".pgal") and pg.locator("#adopt").count() == 0 and "Lavandula" in pg.inner_text("#pdetail"))
    pg.click("#pdetail .back"); pg.wait_for_timeout(150)
    check("Nazad zatvara detalj biljke", not pg.is_visible("#pdetail") and pg.is_visible("#herbs"))
    pg.goto(URL + "#granap"); pg.wait_for_timeout(150)
    check("Granap: višak s imanja, prazno stanje", "Trenutno nema viška" in pg.inner_text("#visak"))
    pg.evaluate('renderVisak([{t:"Crveni luk", kol:"oko 30 kg", cijena:2, jed:"kg", do:"do nedjelje", akcija:true}])')
    pg.fill("#visak li input", "5"); pg.wait_for_timeout(50)
    vh = urllib.parse.unquote(pg.get_attribute("#visak li a", "href"))
    check("Višak: rezervacija po kilogramu", "Crveni luk, 5 kg" in vh and "akcija" in pg.inner_text("#visak").lower())
    pg.evaluate("renderVisak(VISAK)")

    # 9d. stanje imanja i pletivo
    pg.goto(URL + "#imanje"); pg.wait_for_timeout(150)
    check("Imanje ima dnevnik gradnje sa statusima", pg.locator("#stanjeLog li").count() >= 6 and pg.locator("#stanjeLog .tag.gotovo").count() >= 1)
    pg.goto(URL + "#kreativno"); pg.wait_for_timeout(300)
    pg.click('#kreativno .channel a[href="#nura"]'); pg.wait_for_timeout(250)
    check("Nura je pod Kreativno", pg.get_attribute('nav a[href="#kreativno"]', "aria-current") == "page")
    photos = pg.locator('#grid-nura .card[data-id="x-priglavke"] img, #grid-nura .card[data-id="x-carape"] img').count()
    check("Nura: posebna stranica, pletivo s ilustracijama", pg.is_visible("#nura") and photos == 0 and pg.locator('#grid-nura .card[data-id="x-priglavke"]').count() == 1)
    check("Nura: washcloth je Nura × Bossonoga, sekcija o mami", "Nura × Bossonoga" in pg.inner_text("#grid-nura") and pg.locator('#grid-nura .card[data-id="acc-washcloth"]').count() == 1
          and all(w in pg.inner_text("#mama") for w in ["Biografija", "Memoari"]) and "memoar" in urllib.parse.unquote(pg.get_attribute("#memoariAsk", "href")))

    sig = pg.locator("footer .sig")
    check("Potpis: with love, mujmej, malim slovima, Allison", sig.inner_text() == "with love, mujmej" and "Allison" in sig.evaluate("e => getComputedStyle(e).fontFamily"))
    # 10. vanjski linkovi
    unsafe = pg.eval_on_selector_all('a[target=_blank]', "e => e.filter(a => !(a.rel||'').includes('noopener')).map(a => a.href)")
    check("Svi vanjski linkovi imaju zaštitu (noopener)", not unsafe, ", ".join(unsafe))

    # 11. telefon
    m = b.new_page(viewport={"width": 360, "height": 780})
    m.goto(URL); m.wait_for_load_state("networkidle")
    check("Meni je vidljiv i na telefonu", m.is_visible('nav a[href="#kreativno"]'))
    w = 0
    for pgname in ["pocetna", "granap", "bilje", "kreativno", "imanje", "saradnja", "kontakt"]:
        m.goto(URL + "#" + pgname); m.wait_for_timeout(150)
        w = m.evaluate("document.documentElement.scrollWidth")
        if w > 360: break
    check("Na uskom telefonu (360 px) nema širenja u stranu", w <= 360, f"širina {w}px")
    m.click("#openCart")
    check("Korpa na telefonu staje u ekran", m.evaluate("document.getElementById('drawer').getBoundingClientRect().width") <= 360)

    # 12. otpornost: loši linkovi i oštećena korpa
    r = b.new_page(); rerr = []
    r.on("pageerror", lambda e: rerr.append(str(e)))
    r.goto(URL + "#%E0%A4%A"); r.wait_for_timeout(300)
    check("Neispravan link (#%E0%A4%A) ne ruši stranicu", not rerr and r.is_visible("#sta-je"), "; ".join(rerr)[:120])
    r.goto(URL + "#biljka-nepostoji"); r.evaluate("location.reload()"); r.wait_for_timeout(400)
    check("Nepoznata biljka vodi na listu biljaka", r.is_visible("#bilje") and not r.is_visible("#pdetail"))
    r.goto(URL); r.evaluate("""localStorage.setItem('fala-korpa', JSON.stringify([null, 5, 'x', {id: 1}, {id:'nema-ga', qty: 3}, {id:'bb-krofna-100g', qty: 9999}]))""")
    rerr.clear(); r.reload(); r.wait_for_timeout(400)
    check("Oštećena korpa iz preglednika ne ruši stranicu", not rerr and r.inner_text("#count") == "99", "; ".join(rerr)[:120] + " count=" + r.inner_text("#count"))
    r.evaluate("localStorage.setItem('fala-korpa', '{nije json')"); rerr.clear(); r.reload(); r.wait_for_timeout(300)
    check("Korpa koja nije JSON se tiho isprazni", not rerr and r.inner_text("#count") == "0")
    r.evaluate("localStorage.removeItem('fala-korpa')"); r.close()

    # 13. podaci i cijene
    full = (ROOT / "index.html").read_text()
    check("Imanje: 8.940 m² (ne 8.960)", "8.940 m²" in full and "8.960" not in full)
    cat = {x["id"]: x for v in json.loads((ROOT / "src/proizvodi.json").read_text()).values() if isinstance(v, list) for x in v}
    check("Cijene: kuglica za stopala 2, bathbomb 3, krofna 5 KM",
          cat["foot-single"]["price"] == 2 and cat["bb-bathbomb-50g"]["price"] == 3 and cat["bb-krofna-100g"]["price"] == 5)
    check("Nema mini balzama ni soli od 100 i 300 g", not any(k in cat for k in ["balm-mini-5g", "refill-100g", "refill-300g"]))
    check("robots.txt, sitemap.xml i llms.txt postoje", all((ROOT / f).exists() for f in ["robots.txt", "sitemap.xml", "llms.txt"]))

    # 14. sigurnosna zaglavlja
    html = (ROOT / "index.html").read_text()
    check("Stranica ima Content-Security-Policy", "Content-Security-Policy" in html)
    check("Nema skrivenih ključeva ni lozinki u kodu",
          not any(k in html.lower() for k in ["api_key", "apikey", "secret", "password", "token"]))
    b.close()

w = max(len(n) for n, _, _ in results)
for n, ok, info in results:
    print(("PROŠLO  " if ok else "PALO    ") + n.ljust(w) + ("   " + info if (info and not ok) else ""))
print(f"\n{sum(ok for _, ok, _ in results)}/{len(results)} testova prošlo")
