# OPERATOR — korosklo

## Co a proč
Klikatelna ukazka noveho webu KORO-SKLO s.r.o. (Plzen) vcetne administrace obsahu a ukazky CRM: poptavky, cenove nabidky, zakazky, sklad, faktury.

## Kde jsme
Viz STATE.md (generuje harness). Poslední shrnutí operátora: —

## Rozhodnutí
- 2026-11-11: projekt založen.
- 2026-11-11: dělba práce. Factory dostala čistou logiku (C-001 čeština,
  C-002 nabídky, C-003 sklad, C-004 faktury), Claude napsal data ukázky
  a šablony administrace. Všechny čtyři kontrakty zelené, 53 testů.
- 2026-11-11: administrace je světlá, veřejný web zůstává tmavý; sdílejí
  názvy tokenů, aby to byl jeden systém. Zlatá na světlém jen jako plocha
  s tmavým textem, nikdy jako text (`--zlata-tmavá` pro výjimky).
- 2026-11-11: `src/lib/nabidka.mjs` a `cestina.mjs` se kopírují do
  `out/web/assets/lib/` a administrace je importuje v prohlížeči. Živý
  přepočet nabídky tak nemůže utéct od sestavení — je to stejný kód.
- 2026-11-11: data ukázky (poptávky, klienti, nabídky, zakázky, sklad,
  faktury, statistiky) jsou vymyšlená a postavená ke dni 11. 11. 2026.
  Co je skutečné a co ne, je v `data/demo/CO-JE-VYMYSLENE.md`; ten
  dokument jde klientce spolu s ukázkou.
- 2026-11-11: CRM je v ukázce označené jako druhá fáze a samostatná
  zakázka — v panelu, na každé stránce CRM i v nabídce z poptávky.
- 2026-11-11: během běhu Factory se v repozitáři nesáhlo na nic. Šablony
  vznikly ve scratchpadu nad zkušební kopií s dočasnou náhradou za
  `faktura.mjs`; po doběhnutí se zkopírovaly a sestavení vyšlo byte po
  bytu stejně jako se skutečným modulem od Factory.
- 2026-11-11: předávka `data/demo/CO-JE-VYMYSLENE.md` má bránu
  (`tests/test_predavka.py`, 28 testů). Čísla v ní se porovnávají s daty,
  slib „nic se neukládá“ s kódem (žádné localStorage, fetch, cookie),
  den ukázky s `DNES` v `build.mjs` a vynechaný konfigurátor a chatbot
  s šablonami. Ověřeno i naopak: přepsané číslo v dokumentu bránu zčervená.
- 2026-11-11: ukázka je veřejně na GitHub Pages
  (https://chaospalda42.github.io/korosklo-navrh/), repozitář
  ChaosPalda42/korosklo-navrh. Nasazuje ji workflow, které nejdřív sestaví
  web a pustí testy a brány — červené sestavení se nenasadí. `robots.txt`
  zakazuje indexování. Před prvním pushem proběhla kontrola na osobní data
  nad 249 soubory (jen čísla a cesty na obrazovku): žádný cizí e-mail,
  telefon jen zástupný z nápovědy, z přepisu schůzky se v repu neobjevuje
  nic než „Google Analytics“.

## Pravidla projektu
- Stack: python
- Testy: `uv run pytest -q`
- Nic nad rámec harnessu; obecná pravidla jsou v ~/factory/docs.

## Jak spustit
- `factory run` — spustí běh (kontrakty → workeři → brány → checkpointy)
- `factory status` — stav, otevřené balíčky
- `factory packets` — balíčky čekající na rozhodnutí; `factory answer <id> …`

## 2026-11-11 — zakázky: stavy, úprava, mazání a filtr

Po prokliknutí ukázky přišlo zadání: *„Jak můžu měnit stavy zakázky? Upravit jí
případně smazat? … filtrovat podle stavu … za pár let tam bude překážet
hromada hotových zakázek."*

Rozhodnuto a uděláno:
- Logika zakázek patří do knihovny, ne do stránky — kontrakt **C-005**
  (`src/lib/zakazky.mjs`): postup prací, `dalsiStav`, `pocty`, `filtruj`
  (bez diakritiky), `serad` (běžící dopředu podle nejbližší montáže, hotové
  dozadu), `zmenStav`, `oznacKrok`. Zelený na 4 iterace, 32 testů v bráně.
- Termín v budoucnosti vypisoval datum dvakrát, protože `pred()` z cestina.mjs
  umí jen minulost. Místo záplaty kontrakt **C-006** (`src/lib/kdy.mjs`):
  slovní odstup oběma směry. Zelený na 3 iterace.
- Výchozí filtr je **V běhu**, aby hotové zakázky nepřekážely; volby nesou
  počty a jdou kdykoli přepnout na *Hotové* / *Všechny*. Totéž počítá stránka
  i prohlížeč ze stejné knihovny — `src/lib` se kopíruje do
  `out/web/assets/lib/`, takže se filtr po kliknutí přepočítá stejně.
- Mazání se ptá a hláska říká, že v ostré verzi jde zakázka do archivu.
  V ukázce se nic neukládá; předávka `data/demo/CO-JE-VYMYSLENE.md` to teď
  říká i o zakázkách a hlídá to `tests/test_predavka.py`.

Práce běžela ve zkušební kopii ve scratchpadu, protože na projektu jel
`factory run`; do repozitáře šla až po zeleném běhu, bez obou ručních
náhražek knihoven.

## 2026-11-12 — přílohy u zakázek se štítky

Zadání: k zakázce se musí dát nahrát soubory a každý nese štítek, aby bylo
na první pohled vidět, co v příloze je.

- Logika je kontrakt **C-007** `src/lib/prilohy.mjs` (sedm štítků, odhad
  štítku ze jména souboru bez diakritiky, druh podle přípony, lidská
  velikost, limity 20 souborů / 15 MB, řazení a počty). Factory zelená
  na třetí iteraci, 226 testů.
- Administrace jen volá ten modul — prohlížeč si ho bere z
  `assets/lib/prilohy.mjs`, takže web i administrace počítají totéž.
- Řádek zakázky má sponu s počtem, souhrn po štítcích, seznam příloh
  s volbou štítku (přebarvená podle štítku) a plochu na přetažení souborů.
- V ukázce se nic nenahrává: hlášky říkají, co by se stalo. Hlídá to
  `tests/test_predavka.py`, kde je nově i počet příloh proti
  `data/demo/zakazky.json`.

## 2026-11-12 — faktury: doklad, vystavení, zaplacení, export

Zadání: ukázka faktur. Druhá polovina zadání z 12. 11.

- Logika je kontrakt **C-008** `src/lib/platba.mjs`: IBAN z českého čísla
  účtu (kontrolní číslice mod 97 po blocích), `vystav` (stav, datum,
  splatnost přes `posunDnu`), `oznacZaplacenou` a CSV pro účetní
  (středníky, CRLF, datum `d.m.yyyy`, desetinná čárka bez tisíců).
  Factory zelená na čtvrté iteraci, 306 testů.
- Každá z osmi faktur má **svůj doklad k tisku** `faktura-<číslo>.html`
  s dodavatelem, odběratelem, položkami, rozpisem DPH a platebními údaji
  včetně IBAN. Čísla na dokladu počítá `souhrn` z `nabidka.mjs` — ten samý
  kód jako u nabídek.
- Faktury dostaly položky (`data/demo/faktury.json`), takže částka už není
  ručně napsané číslo: `tests/test_predavka.py` ji přepočítává z položek.
- Seznam umí **vystavit návrh** a **označit zaplacenou**; dlaždice
  (po splatnosti / vystavené / zaplacené) se přepočítají na místě přes
  `prehled` z `faktura.mjs`.
- **Export pro účetní** složí CSV v prohlížeči a nabídne ho ke stažení
  (`faktury-RRRR-MM-DD.csv`, BOM kvůli Excelu). Nic se nikam neposílá.
- Číslo účtu v `data/demo/platba.json` je zástupné; předávka to říká
  a brána hlídá, že se to číslo v předávce opravdu objeví.
- Při kontrole proti skutečnému modulu se našla **chyba v mém akceptačním
  testu**: u návrhu jsem v očekávaném řádku CSV nechal prázdné pole Klient,
  takže modul klienta u návrhů zahazoval. Test je opravený a přibyl k němu
  druhý, který tvrdí, že stav na jméno klienta nesmí sahat. Modul to opraví
  Factory dalším během C-008.
- Opravená i stará chyba v `crm.mjs`: hlavička dodavatele brala
  `site.ulice/psc/mesto/ico`, které v `site.json` nejsou, takže na nabídce
  byla prázdná adresa a „IČ “. Teď to sází jeden společný `znackaDodavatele`.
- Návrh 2026-0115 nemá datum vystavení ani splatnost (v seznamu i na dokladu
  je pomlčka) — jinak by řádek tvrdil „vystaveno 10. 11.“ a zároveň nabízel
  tlačítko *Vystavit*. Datum dosadí až vystavení. V historii klienta se
  nevystavená faktura neukazuje.

## 2026-11-12 — fakturu lze vystavit přímo ze zakázky

Zadání: *„Já bych chtěl mít možnost vytvořit tu fakturu přímo ze zakázky.."*

- Logika je kontrakt **C-009** `src/lib/fakturace.mjs`: `dalsiCislo` (další
  volné číslo v roce ve tvaru RRRR-NNNN), `fakturaZakazky` (která faktura už
  ze zakázky vznikla), `lzeFakturovat` (důvod, proč ne, a varování u nehotové
  zakázky) a `zeZakazky` (návrh faktury — klient, popis a hluboká kopie
  položek z nabídky, celkem přes `souhrn`). Factory zelená na pátou iteraci,
  377 testů.
- Řádek zakázky má v přehledu nové pole **Faktura**: číslo s odznakem stavu
  a prokliknutím na doklad, nebo pomlčku. Dokud faktura není, je v akcích
  tlačítko *Vystavit fakturu*; u nehotové zakázky se nejdřív zeptá
  („obvykle se fakturuje až po předání“) a jde to potvrdit.
- Prohlížeč bere `zeZakazky` z `assets/lib/fakturace.mjs`, takže částka na
  nové faktuře vyjde stejně jako na dokladu ze sestavení. Ověřeno na
  Z-2026-0030: nová faktura 2026-0116 na 114 363 Kč = `souhrn` nabídky
  2026-0041.
- Číslo se nepřidělí dvakrát: `dalsiCislo` kouká na čísla faktur, která
  stránka nese v `faktury-json`. Brána navíc hlídá, že žádné dvě faktury
  nevznikly z jedné nabídky a že každá zakázka míří na existující nabídku.
- Ukázka nic neukládá — předávka to říká i o faktuře udělané ze zakázky.

## 2026-11-12 — z nabídky i z faktury je vidět zakázka

Zadání: *„Z faktury jsem se prokliknul na nabídku, ale už nevím, k jaké ta
nabídka patří zakázce.. To tam někde musí být vidět a k prokliku.."*

- Nahoře na nabídce i na faktuře je **pás souvislostí**: zakázka — nabídka —
  faktura. Ta, na které stojíme, je bez odkazu; ostatní jsou proklik. Na tisku
  se pás neobjeví.
- Řádek zakázky dostal `id`, takže se na konkrétní zakázku dá odkázat
  (`zakazky.html#Z-2026-0028`). Administrace proklik dotáhne: když zakázku
  schovává filtr (hotové se standardně neukazují), přepne se na *Všechny*,
  řádek rozbalí, odskočí na něj a na chvíli ho zvýrazní.
- V seznamu nabídek je u nabídky vidět i číslo zakázky, která z ní vznikla.
- Když z nabídky ještě nic nevzniklo, zůstávají v akcích původní tlačítka
  *Udělat zakázku* a *Vytvořit fakturu*; jinak se z nich stanou odkazy na to,
  co už existuje.
- Brána `tests/test_prokliky.py` (28 testů) **staví web a čte hotové HTML**:
  pro každou nabídku i fakturu kontroluje proti datům, že odkaz na zakázku
  (a na doklad faktury) opravdu existuje, a že žádný nevede tam, kde nic není.
  Ověřeno i naopak — bez té kotvy brána zčervená.

## 2026-11-26 — věci ze schůzky s klientkou

Michael měl s klientkou schůzku (přepis `~/Downloads/Čtvrtek - 26.11.26 -
10.56 - Chrome.md`, osobní záznam — ze stroje neodchází). Zapracované:

- **Logo** v hlavičce je výrazně větší (manžel klientky ho měl za slabé);
  po odrolování se zmenší, ať lišta nepřekáží. Lišta sama roste a klesá s ním.
- **Úvodní animace loga** při prvním příchodu na web: logo se složí ze tří
  skel a dopíše se jméno. Nic se neukládá — první příchod se pozná z referreru
  a z typu navigace (`performance.getEntriesByType("navigation")`), takže
  brána „nic se neukládá“ zůstává zelená. Respektuje `prefers-reduced-motion`
  a končí `visibility:hidden` přes `animation-fill-mode`, takže vrstva zmizí
  i kdyby JavaScript přestal fungovat.
- **Recenze** píšou zákazníci přímo na webu, majitelka je schvaluje
  v administraci. Výslovně **ne** z Googlu. Logika je kontrakt **C-010**
  (`src/lib/recenze.mjs`): kontrola formuláře, průměr, histogram, výpis
  na web, změna stavu, hledání. Stejný modul počítá pro veřejný web
  i pro administraci — `web.js` je proto taky ES modul. V demu je
  10 vymyšlených recenzí (7 na webu, 2 nové, 1 skrytá).
- **Kontaktní formulář**: z detailu služby i realizace přijde druh práce
  předvyplněný (`kontakt.html?druh=…`) a je u něj nápověda, že se dá změnit.
- **Hledání v Textech na webu** v administraci — Michael ho na schůzce slíbil
  („v ukázce to nemám, moje chyba“). Filtruje políčka i celé skupiny.
- **SEO a GEO**: každá stránka má canonical a schema.org
  `HomeAndConstructionBusiness` složený z `data/site.json` (adresa, otevírací
  doba, působnost, katalog služeb, průměr z recenzí), detail služby `Service`,
  stránka recenzí `ItemList` s recenzemi. Nově se staví `sitemap.xml`
  a `llms.txt` — strojově čitelný souhrn webu pro jazykové modely, celý
  z dat, žádný ručně psaný údaj. Jeden přepínač `UKAZKA` v `build.mjs` drží
  ukázku mimo vyhledávače (noindex + `robots.txt`); na ostrém webu se
  obrátí a do `robots.txt` přijde odkaz na sitemapu. Administrace zůstává
  noindex vždycky. Brána `test_ukazka_se_neindexuje` to hlídá.
- **Předávka** `data/demo/CO-JE-VYMYSLENE.md` doplněná o recenze (že jsou
  vymyšlené a že se z Googlu nic netahá), o to, že administrace nepřidává
  ani nemaže celé stránky, a o celou sekci k SEO/GEO. Brána dostala dvě
  nová čísla (10 recenzí, 7 schválených) a kontrolu indexování.

Před pushem proběhla kontrola, jestli se do nového obsahu nedostalo něco
z přepisu: 180 kandidátů z přepisu proti 18 změněným souborům, na obrazovku
jen čísla a cesty. Jména a místa v demo recenzích: 26 kusů, 0 shod s přepisem.
Build 65 stránek, `uv run pytest -q` zelené (486 testů), nasazeno pushem
na `main` (commit 88e6172).

Otevřené: logo ještě neprošlo schválením klientky (má se na ně podívat před
odsouhlasením vzhledu), přístupy na hosting klientka nedodala — bez nich se
ostrá verze nasadit nedá. Termín **7. 12.**

### 2026-11-26 odpoledne — formulář seděl na rámu

Michael: *„Ta pole jsou příliš nalepená na tom rámu."* Příčina nebyla
v hodnotě odsazení, ale v zápisu: inline styl
`padding:clamp(1.5rem,1rem+2vw,2.5rem)` je neplatné CSS — `+` musí mít kolem
sebe mezery — takže prohlížeč zahodil celou deklaraci a formulář měl
`padding: 0`. Stejný zápis byl i u formuláře recenzí a u středu stránky 404.
Odsazení je teď v `style.css` (`.formular.tabule`, `.stred-stranky`) správně
zapsané a novou bránou `tests/test_styly.py` projde matematika v CSS i
v inline stylech šablon (ověřeno i naopak: před opravou byla červená).
Změřeno v prohlížeči, ne odhadnuto: 40 px na šířku 1280, 37 px na 1024.

## 28. 11. 2026 — zpráva klientky (čtyři body)

Klientka napsala e-mail (přes Michaela) se čtyřmi připomínkami; přílohy
s fotkami k nám nedorazily. Zapracováno v f8b6586:

1. **Úvodní fotky bez pergoly** — manžel ji tam nechce. Hero na domovské
   stránce je fotka 10 (zábradlí u dřevěného schodiště), pergola vypadla
   i z výběru služeb a realizací na úvodu (`MIMO_UVOD` ve `web.mjs`).
   Služba i realizace zůstávají, jen ne na domovské stránce.
2. **Texty formulářů od klientky doslova** a nově v datech:
   `texty.kontakt.napoveda` (pole Zpráva) a `texty.vyzva` (výzva na konci
   stránek, dřív natvrdo v `casti.mjs`). Obojí jde přepsat v administraci.
3. **Patička** — sloupec Služby má všech jedenáct (byl `slice(0, 6)`),
   v sloupci Web přibyl odkaz Recenze (dosud vedl na recenze jen úvod,
   přestože předávka tvrdila opak).
4. **Přehled služeb bez dělení na domácnosti a firmy** — jeden seznam pod
   `texty.sluzby` (nadpis „Skleněná řešení na míru“, perex, výzva „Vaše
   představa. Naše zkušenosti.“). Štítek Na míru / Pro firmy zmizel i
   z administrace; pole `vetev` v `data/sluzby.json` zůstává nepoužité.

Pro klientku sepsáno v `data/demo/ZMENY-PODLE-ZPRAVY-28-11.md`.

Otevřené: fotky z přílohy (nedorazily) a video z velké montáže — doporučeno
na Realizace nebo Pro designéry, ne na úvod. Čeká se na soubor nebo odkaz.

## 28. 11. 2026 (podruhé) — dorazily přílohy klientky

Michael doplnil `fwdpipomnkyweb.zip` (5 souborů). Snímky změnily výklad
bodu 2: **KF 1 je výzva na konci úvodní stránky**, **KF 2 výzva pod
seznamem služeb** — ne nápověda u pole Zpráva, jak jsme odhadli ze
samotného textu. Opraveno v b64880d:

- `texty.vyzva` = KF 1 (nadpis „Napište nám, co potřebujete.“, aby se
  „představa“ neopakovala), `texty.sluzby.vyzva*` = KF 2,
  `texty.realizace.vyzva*` = třetí text („Vaše představa. Naše
  zkušenosti.“) pod galerií realizací. `kontakt.napoveda` zpátky původní.
- Snímek „11 služeb“ je sekce *Co děláme* na úvodní stránce → nese nadpis
  a odstavec od klientky; stránka Služby má stejný nadpis bez odstavce.
- Fotka z přílohy (IMG_3355.HEIC) je nová úvodní fotka, kód 35. Ořez
  3200×5112+0+600 na madlo a kování, metadata smazána, originál
  v `zdroje/fotky-od-klientky/puvodni/`.
- `tools/fotky.py` čte dvě složky zdrojů a píše do `fotky.json` pole
  `zdroj`; brána `test_predavka` počítá zvlášť fotky z jejího webu (34)
  a od klientky (1), aby předávka nemohla tvrdit, že je všechno z galerie.

Otevřené: video z velké montáže (čeká se na soubor nebo odkaz na YouTube).

## 28. 11. 2026 — potřetí: místo pro video z montáže

Michael: „Ano, připrav místo.“ Video od klientky ještě nedorazilo, takže se
připravilo místo, které se zaplní jedním políčkem v administraci.

- Jedno políčko v datech rozhoduje, co se ukáže: `texty.realizace.videoOdkaz`
  (administrace → Texty na webu → *Realizace — video a výzva*). Rozpoznání
  odkazu je v `src/lib/video.mjs`, aby ho četl web i brána — ne dvě pravidla.
- Tři stavy: prázdné políčko = v ukázce držené místo s přerušovanou hranou,
  na ostrém webu nic (`ctx.ukazka`); odkaz na YouTube = fotka s tlačítkem
  a přehrávač se vkládá teprve po kliknutí (v HTML není žádný `<iframe>`
  a nikam se nic nenačítá); název souboru = vlastní přehrávač s
  `preload="none"`, soubor patří do `src/assets/video/` (build kopíruje
  celé `src/assets`).
- Brána `tests/test_video.py` (19 testů): vykreslí blok ve všech stavech
  v Node a hledá v hotovém HTML. Ověřeno mutací — `<iframe>` vložený rovnou
  do šablony ji shodí. Celkem 534 testů zeleně.
- Blok je na *Realizacích* mezi galerií a výzvou, kotva `#video`.
- Do předávky přibylo, že nadpis a odstavec nad videem jsou náš vzor a že
  držené místo vidí jen ukázka.

Otevřené: soubor nebo odkaz na video od klientky.

### Rozhodnutí 28. 11. 2026

Michael: *„Stačí Realizace.“* Místo pro video zůstává jen na stránce
*Realizace*, na *Pro designéry a firmy* se nepřidává.

## 30. 11. 2026 — nová úvodní obrazovka z fotek od klientky

Klientce se nelíbilo hero s její fotkou venkovního schodiště a poslala
balík 54 fotek z realizací (složky *Archiv 2/3/4* v zásilce byly přesné
kopie, unikátních je 54). Roztřídily je lokální modely, na obrazovku šly
jen počty a kategorie.

Dvě věci, které z toho vypadly a platí dál:

- **Všech 54 fotek je na výšku, z mobilu.** HEIC si rotaci nese v kontejneru,
  ne v EXIF tagu 274; `sips -s format jpeg` ji zahodí a fotka vyjede otočená
  o 90°. Při dalším importu z HEIC se orientace bere z `mdls
  -name kMDItemPixelWidth/Height` a dorovnává `magick -rotate 90`.
- **Fotka na výšku přes celou šířku hera je pruh přes střed.** Proto je koláž
  *vedle* textu (`hero--pul`), ne pod ním. Rozhodnutí drží
  `tests/test_hero.py::test_kolaz_stoji_vedle_textu`; prázdné `uvod.kolaz`
  vrátí hero k jedné fotce.

Do ukázky šly čtyři fotky (kódy 36–38, 41), vidět jsou první dvě. Zdrojům
se maže EXIF už při převodu (`magick -strip`).

Video z montáže v zásilce je zmenšená kopie z chatu: 464 × 832, 60 fps,
28 s. Na web nestačí, požádáno o originál. Místo pro video na *Realizacích*
zůstává držené.

Pro klientku sepsáno v `data/demo/ZMENY-PODLE-FOTEK-30-11.md`.

## 30. 11. 2026 — varianta hera bez fotek (větev, nenasazeno)

Michael: „Můžeme tam zkusit použít to jejich logo.. Ale nenasazuj to do
ukázky prosím, jen screenshot bych jim poslal.“ Hotovo na větvi
**`navrh/hero-znacka`** (commit `e750cc8`), `main` zůstává na koláži.

Varianta: místo koláže stojí na úvodní obrazovce značka klientky velká
vpravo, tmavé sklo se šikmým odleskem, textový panel bez rámečku. Na
mobilu se značka zmenší do pravého horního rohu a ztlumí, pod ní je
stínítko, aby perex zůstal čitelný.

Přepíná se **daty, ne kódem**: `uvod.kolaz: []` + `znak: true` v
`src/templates/web.mjs`. Brány na koláž (`tests/test_hero.py`) proto mají
`skipif` na prázdnou koláž — sada je zelená v obou podobách.

**Dopsáno týž den (Michael: „nasaď to vedle“):** větev je sloučená do
`main` a ukázka stojí na dvou adresách. `/` má koláž z fotek, `/znacka/`
značku. Je to **druhý build téhož zdroje**, ne druhá větev kódu:
`VARIANTA=znacka node build.mjs` staví do `out/web/znacka/` a přepíše jen
`uvod.kolaz` (prázdné) a `uvod.znak` (true). Pořadí je dané — hlavní build
maže celé `out/web`, varianta musí až po něm; v `pages.yml` je to krok
*Postavit obě adresy ukázky* až za testy. Pruh nahoře říká, na které
podobě člověk je, a vede na tu druhou. Brána `tests/test_varianta.py`.

Pozor: `znacka.webp` je rastr 303 × 337, takže přes 530 px výšky už se
táhne. Kdyby se varianta nasazovala, chce to značku ve vektoru nebo větší
rastr od klientky.
