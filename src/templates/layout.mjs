/** Rozvržení stránky: hlava dokumentu, hlavička, patička. */

import { h, odkaz, koren } from "../lib/cesty.mjs";
import { podpisAutora } from "./podpis.mjs";
import { podnik } from "./seo.mjs";

export const MENU = [
  ["sluzby/index.html", "Služby"],
  ["realizace/index.html", "Realizace"],
  ["pro-designery.html", "Pro designéry a firmy"],
  ["o-nas.html", "O nás"],
  ["kontakt.html", "Kontakt"],
];

/** Hlavička s logem a menu. */
export function hlavicka(ctx) {
  const { stranka, site } = ctx;
  const z = koren(stranka);
  const aktivni = (cil) => {
    const stejna = cil === stranka;
    const sekce = cil.endsWith("/index.html") && stranka.startsWith(cil.slice(0, cil.indexOf("/") + 1));
    return stejna || sekce ? ' aria-current="page"' : "";
  };
  const polozky = MENU.map(([cil, text]) =>
    `<a href="${odkaz(stranka, cil)}"${aktivni(cil)}>${h(text)}</a>`).join("");
  return `
<header class="hlava" data-hlava>
  <div class="obal hlava__vnitrek">
    <a class="znacka" href="${odkaz(stranka, "index.html")}" aria-label="${h(site.firma)} — domovská stránka">
      <img class="znacka__sklo" src="${z}assets/img/znacka-mala.webp" width="303" height="337" alt="">
      <img class="znacka__slovo" src="${z}assets/img/slovo.svg" width="706" height="232" alt="${h(site.znacka)}">
    </a>
    <button class="prepinac-menu" type="button" aria-expanded="false" aria-controls="menu" data-prepinac-menu>
      <span aria-hidden="true">☰</span> Menu
    </button>
    <nav class="menu" id="menu" aria-label="Hlavní rozcestník" data-menu>
      ${polozky}
      <a class="tl tl--hlavni tl--maly" href="${odkaz(stranka, "kontakt.html")}">Nezávazná poptávka</a>
    </nav>
    <a class="tl tl--hlavni tl--maly" href="${odkaz(stranka, "kontakt.html")}">Nezávazná poptávka</a>
  </div>
</header>`;
}

/** Pruh „tohle je ukázka" nad hlavičkou.
 *
 *  Ukázka stojí na dvou adresách, které se liší jen úvodní obrazovkou (fotky
 *  od klientky / její značka — viz VARIANTA v `build.mjs`). Pruh proto říká,
 *  na které z nich člověk je, a vede na tu druhou: jinak si je klientka
 *  poplete a nepozná, co porovnává. Rozhodnuto 30. 11. 2026 (Michael:
 *  „nasaď to vedle"), hlídá `tests/test_varianta.py`. */
export function pruhUkazky(ctx) {
  const z = koren(ctx.stranka);
  const crm = `<a href="${odkaz(ctx.stranka, "administrace/index.html")}">ukázka administrace a CRM</a>`;
  // první položka je ta, na které člověk zrovna je, druhá vede na tu druhou
  const druha = ctx.varianta === "znacka"
    ? `podoba s logem · <a href="${z}../index.html">podoba s fotkami</a>`
    : `podoba s fotkami · <a href="${z}znacka/index.html">podoba s logem</a>`;
  return `<div class="pruh-ukazky">Ukázka nového webu pro ${h(ctx.site.firma)} — `
    + `${druha} · ${crm}</div>`;
}

/** Patička. */
export function patka(ctx) {
  const { stranka, site, sluzby } = ctx;
  const z = koren(stranka);
  const a = site.adresa;

  const sloupec = (nadpis, polozky) => `
    <div>
      <h4>${h(nadpis)}</h4>
      <ul>${polozky.map(([cil, text]) =>
        `<li><a href="${odkaz(stranka, cil)}">${h(text)}</a></li>`).join("")}</ul>
    </div>`;

  const doba = site.oteviraciDoba.map((d) =>
    `<span>${h(d.den)}</span><span>${h(d.od ? `${d.od}–${d.do}` : "zavřeno")}</span>`).join("");

  const telefony = site.telefony.map((t) => `
    <div class="pata__telefon">
      <span class="pata__role">${h(t.role)}</span>
      ${t.cisla.map((c) => `<a href="tel:${h(c.replace(/\s/g, ""))}">${h(c)}</a>`).join("")}
    </div>`).join("");

  return `
<footer class="pata">
  <div class="obal">
    <div class="pata__mrizka">
      <div class="pata__znacka">
        <img src="${z}assets/img/znacka.webp" width="303" height="337" alt="">
        <img src="${z}assets/img/slovo.svg" width="706" height="232" alt="${h(site.znacka)}" style="height:1.3rem;margin-bottom:1rem">
        <address>
          ${h(site.firma)}<br>
          ${h(a.ulice)}<br>${h(a.psc)} ${h(a.mesto)}<br>
          <br>
          IČO ${h(site.ic)}<br>
          DIČ ${h(site.dic)}
        </address>
      </div>
      ${sloupec("Služby", sluzby.map((s) => [`sluzby/${s.id}.html`, s.nazev]))}
      ${sloupec("Web", [
        ["sluzby/index.html", "Všechny služby"],
        ["realizace/index.html", "Realizace"],
        ["recenze.html", "Recenze"],
        ["pro-designery.html", "Pro designéry a firmy"],
        ["velkoobchod.html", "Velkoobchod"],
        ["o-nas.html", "O nás"],
        ["kontakt.html", "Kontakt a poptávka"],
      ])}
      <div>
        <h4>Spojení</h4>
        ${telefony}
        <p style="margin-top:1rem"><a href="mailto:${h(site.email)}">${h(site.email)}</a></p>
        <h4 style="margin-top:1.75rem">Otevírací doba</h4>
        <div class="pata__doba">${doba}</div>
      </div>
    </div>
    <div class="pata__spodek">
      <p>© ${new Date().getFullYear()} ${h(site.firma)} · <a href="${odkaz(stranka, "ochrana-osobnich-udaju.html")}">Ochrana osobních údajů</a></p>
      ${podpisAutora(h(site.domena))}
    </div>
  </div>
</footer>`;
}

/** Úvodní vrstva: logo se složí ze tří skel a dopíše se jméno.
 *  Ukáže se jen tehdy, když skript v hlavě dokumentu nasadil data-uvod="ano";
 *  jinak ji CSS vůbec nezobrazí a animace sama skončí stavem visibility:hidden,
 *  takže web zůstane přístupný i kdyby JavaScript dál nefungoval. */
export function uvodniAnimace(z) {
  const dil = (c) => `<img class="uvod__dil uvod__dil--${c}" src="${z}assets/img/znacka-mala.webp" width="303" height="337" alt="">`;
  return `<div class="uvod" data-uvod-vrstva aria-hidden="true">
  <div class="uvod__logo">
    <div class="uvod__znacka">${dil(1)}${dil(2)}${dil(3)}<span class="uvod__odlesk"></span></div>
    <img class="uvod__slovo" src="${z}assets/img/slovo.svg" width="706" height="232" alt="">
  </div>
</div>`;
}

/** Celá stránka. */
export function stranka(ctx, { titulek, popis, telo, trida = "", bezPruhu = false, obrazek = null, data = "" }) {
  const { stranka: s, site } = ctx;
  const z = koren(s);
  const plnyTitulek = titulek ? `${titulek} | ${site.znacka}` : `${site.znacka} — ${site.podtitul} v Plzni`;
  const og = obrazek ? `${site.web}/${obrazek}` : null;
  /* Adresa stránky na ostrém webu — i v ukázce, ať je vidět, jak to bude. */
  const adresa = `${site.web}/${s === "index.html" ? "" : s}`;

  return `<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${h(plnyTitulek)}</title>
<meta name="description" content="${h(popis)}">
<meta name="theme-color" content="#090d10">
<link rel="icon" href="${z}assets/img/favicon.png" sizes="64x64">
<link rel="preload" href="${z}assets/fonts/Barlow-600-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="${z}assets/fonts/Inter-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="${z}assets/style.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="${h(site.firma)}">
<meta property="og:title" content="${h(plnyTitulek)}">
<meta property="og:description" content="${h(popis)}">
<meta property="og:locale" content="cs_CZ">
<meta property="og:url" content="${h(adresa)}">
${og ? `<meta property="og:image" content="${h(og)}">` : ""}
<link rel="canonical" href="${h(adresa)}">
<meta name="robots" content="${ctx.ukazka ? "noindex, nofollow" : "index, follow"}">
${podnik(ctx)}
${data}
<script>
/* Úvodní animace loga se pustí jen při prvním příchodu na web. Nic se nikam
   neukládá: poznáme to z referreru a z typu navigace. Atribut se nasazuje
   už tady v hlavě, aby vrstva nenaskočila až po vykreslení stránky. */
(function () {
  try {
    if (matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var n = performance.getEntriesByType("navigation")[0];
    if (n && (n.type === "reload" || n.type === "back_forward")) return;
    var r = document.referrer || "";
    if (r && r.indexOf(location.origin + "/") === 0) return;
    document.documentElement.dataset.uvod = "ano";
  } catch (e) {}
})();
</script>
</head>
<body class="${trida}">
${uvodniAnimace(z)}
<a class="preskocit" href="#obsah">Přeskočit na obsah</a>
${bezPruhu ? "" : pruhUkazky(ctx)}
${hlavicka(ctx)}
<main id="obsah">
${telo}
</main>
${patka(ctx)}
<script type="module" src="${z}assets/web.js"></script>
</body>
</html>
`;
}
