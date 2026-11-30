# Co je v ukázce vymyšlené a co je skutečné

Ukázka je postavená ke dni **11. 11. 2026** (den schůzky). Všechna data
v administraci a CRM jsou vymyšlená — jde o to ukázat, jak by to vypadalo
a jak by se v tom pracovalo, ne o skutečné zákazníky.

## Skutečné (z dnešního webu korosklo.cz)

- **Fotky realizací** — 34 fotek je z galerie `korosklo.cz/nase-prace/`.
- **Fotky od vás** — 5 fotek jste nám poslala: jednu e-mailem 28. 11. 2026
  (venkovní schodiště se skleněným zábradlím) a čtyři 30. 11. 2026 z balíku
  vašich fotek z realizací — ty jsou v koláži na úvodní stránce. Metadata
  jsme všem smazali, takže v nich nezůstalo místo ani čas pořízení.
- **Texty služeb** — všech jedenáct, doslova.
- **Text „o nás“** — pět odstavců, doslova z `korosklo.cz/o-nas/`.
- **Údaje firmy** — KORO-SKLO s.r.o., IČ 64357783, DIČ CZ64357783,
  Na Roudné 1134/68, 301 00 Plzeň, info@korosklo.cz, telefony a otevírací doba.
- **Logo** — nové logo od klientky.

## Vymyšlené (náš vzorový obsah)

### Web
- **Názvy realizací, místa, roky a technické parametry.** Fotky jsou vaše,
  popisky k nim jsou náš vzor. Doplníme je podle pravdy.
- **Nadpis a odstavec nad videem** na stránce *Realizace* jsou náš vzor —
  přepsat se dají v administraci.

### Web — recenze
- **Všech 10 recenzí** je vymyšlených, včetně jmen a měst. Na webu je vidět
  **7 schválených**, dvě čekají v administraci na schválení a jedna je skrytá,
  aby bylo vidět, jak se recenze schová. Na hotovém webu budou jen skutečné
  recenze od vašich zákazníků — a jen ty, které schválíte. Z Googlu se nic
  netahá, recenze píšou lidé přímo na webu.
- Průměr hodnocení i počty u hvězdiček se počítají z těch recenzí, nejsou
  napsané ručně — na ostrém webu se budou počítat ze skutečných.

### Administrace — nástěnka
- **Všechna čísla statistik** (návštěvy, zobrazení, poptávky, kliknutí na telefon,
  graf po dnech, nejčtenější stránky, zdroje, zařízení, hledané výrazy).
  Na hotovém webu je sem natáhne Google Analytics 4 — majitelka se do GA4
  nemusí vůbec přihlašovat.

### Administrace — poptávky
- **Všech 12 poptávek** včetně jmen, telefonů, e-mailů a textů. Jména jsou
  vymyšlená, e-maily na smyšlené doméně `example.cz`.
- Fotky „od zákazníka“ u poptávek jsou vaše fotky z galerie, použité jako vzor.

### CRM (druhá fáze — samostatná zakázka)
- **10 klientů** v kartotéce — jména, firmy, IČ, adresy, poznámky.
- **9 cenových nabídek** — čísla, položky, ceny, slevy, platnost.
- **4 zakázky** s postupem prací.
- **16 příloh u zakázek** — jen jména souborů se štítky (smlouva, zaměření,
  návrh, fotka, atest). Žádné soubory v ukázce nejsou a nic se nenahrává.
- **16 skladových karet** a 8 pohybů na skladě.
- **8 faktur** včetně částek, položek a splatností. Každá má svůj doklad
  k tisku s rozpisem DPH. Z řádku zakázky se dá udělat faktura rovnou —
  položky i klient se vezmou z nabídky, číslo se přidělí další volné.
- **Číslo účtu 123456789/0800** na fakturách je zástupné. IBAN se z něj
  počítá, takže jakmile dodáte svoje číslo, přepočítá se samo.

Ceny v nabídkách jsou nastavené tak, aby čísla vypadala rozumně, ale nejsou
to vaše ceny. Před ostrým provozem se naplní vaše.

## Co v ukázce nefunguje

- **Nic se neukládá.** Změny textů, přesuny fotek, úpravy nabídky, posun,
  úprava a smazání zakázky, faktura udělaná ze zakázky i vystavení
  a zaplacení faktury žijí jen do obnovení stránky — ukázka je statická,
  bez serveru a bez databáze.
- **Export pro účetní** si soubor poskládá přímo v prohlížeči a nikam ho
  neposílá. Je to obyčejná tabulka se středníky, kterou otevře i Excel.
- **Poptávkový formulář na webu neposílá e-mail.** Ukáže jen hlášku, co by se stalo.
- **Formulář recenze na webu nic neodesílá.** Hlídá, co je vyplněné špatně
  (ta kontrola je hotová a použije se i na ostrém webu), ale pak jen ukáže
  hlášku. Schválení a skrytí recenze v administraci drží taky jen do obnovení
  stránky.
- **Místo pro video z montáže** na stránce *Realizace* je zatím prázdné —
  čekáme na soubor nebo odkaz na YouTube. Rámeček s přerušovanou hranou
  vidíte jen v ukázce; na hotovém webu by tam zatím nebylo nic. Až video
  vložíte, návštěvník nejdřív uvidí jen fotku s tlačítkem a přehrávač
  z YouTube se načte teprve po kliknutí — do té doby odtud na YouTube
  nejde žádný požadavek.
- **Administrace nepřidává ani nemaže celé stránky.** Mění texty, fotky,
  kontakty a realizace — struktura webu zůstává, jak je navržená.
- **Přihlášení do administrace nic nekontroluje.** Stačí kliknout na *Přihlásit se*.
- **Tisk nabídky** používá tiskový dialog prohlížeče (odtud se dělá i PDF).
  V ostré verzi bude PDF generované na serveru.

## Vyhledávače a AI asistenti (SEO a GEO)

- Každá stránka nese **strukturovaná data** podle schema.org: údaje firmy,
  adresu, otevírací dobu, působnost, seznam služeb a průměr recenzí ve tvaru,
  kterému rozumí vyhledávač. Skládají se z dat webu, nepíšou se ručně, takže
  se nemůžou rozejít s tím, co je na stránce.
- **`/sitemap.xml`** — mapa všech veřejných stránek pro vyhledávače.
- **`/llms.txt`** — strojově čitelný souhrn webu pro jazykové modely
  a AI asistenty: kdo jste, co děláte, kde, kontakty, otevírací doba, postup
  zakázky a hodnocení. Když se někdo zeptá asistenta na sklenáře v Plzni,
  má odkud vzít fakta, a nemusí si je domýšlet z obrázků.
- **Ukázka je schválně skrytá před vyhledávači** (`noindex` v hlavě stránky
  a zákaz v `robots.txt`), ať nekonkuruje vašemu dnešnímu webu. Na ostrém webu
  se to jedním přepínačem obrátí: indexování se zapne a do `robots.txt` přijde
  odkaz na sitemapu. Administrace zůstane skrytá vždycky.

## Co je v ukázce záměrně vynechané

Podle schůzky: **cenový konfigurátor** a **chatbot** v zadání nejsou.
Web je **jen česky**, jeden jazyk.
