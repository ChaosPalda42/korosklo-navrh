/** Opakující se části stránek. */

import { h, odkaz, koren } from "../lib/cesty.mjs";
import { fotkaKarta, fotkaPlna, fotkaHero } from "../lib/obrazky.mjs";
import { rozpoznej } from "../lib/video.mjs";

/** Hero se skleněným panelem. Na pozadí je buď jedna fotka (`kod`), nebo
 *  koláž z několika (`kody`) — dlaždice posazené vedle sebe jako tabule ve
 *  výloze. Koláž unese i fotky z mobilu: žádná nenese stránku sama.
 *
 *  `pul` koláž přesune vedle textu místo pod něj. Fotky od klientky jsou
 *  všechny na výšku a ve vysoké dlaždici vedle textu se skoro neořezávají;
 *  pod textem by se z nich viděl jen pruh přes střed. Hlídá to
 *  `tests/test_hero.py`. */
export function hero(ctx, { kod, kody = [], nadpis, perex, akce = [], kratky = false, pul = false, znak = false, popisFotky = "" }) {
  const s = ctx.stranka;
  const pozadi = kody.length
    ? `<div class="hero__foto hero__foto--kolaz">${kody.map((k) =>
        // Plná fotka, ne ořez z karty: dlaždice je vysoká a ořez 3:2 by z fotky
        // na výšku nechal jen pruh přes střed. Ořezat si ji smí až CSS.
        `<div class="hero__dilek">${fotkaPlna(s, k, "", ctx.fotky, { sizes: "(max-width: 40rem) 50vw, 25vw", lazy: false })}</div>`).join("")}</div>`
    : znak
      ? `<div class="hero__znak" aria-hidden="true">
           <span class="hero__zar"></span>
           <img src="${koren(s)}assets/img/znacka.webp" width="303" height="337" alt="">
         </div>`
    : kod ? `<div class="hero__foto">${fotkaHero(s, kod, popisFotky)}</div>` : "";
  return `
<section class="hero${kratky ? " hero--kratky" : ""}${kody.length && pul ? " hero--pul" : ""}${znak ? " hero--znak" : ""}">
  ${pozadi}
  <div class="obal hero__obsah">
    <div class="tabule odlesk hero__panel">
      <h1>${h(nadpis)}</h1>
      ${perex ? `<p>${h(perex)}</p>` : ""}
      ${akce.length ? `<div class="hero__akce">${akce.map(([cil, text, hlavni]) =>
        `<a class="tl ${hlavni ? "tl--hlavni" : "tl--obrys"}" href="${odkaz(s, cil)}">${h(text)}</a>`).join("")}</div>` : ""}
    </div>
  </div>
</section>`;
}

/** Pás čísel pod herem. */
export function fakta(polozky) {
  return `
<div class="obal">
  <dl class="fakta">
    ${polozky.map(([cislo, popis]) => `<div><dt>${h(cislo)}</dt><dd>${h(popis)}</dd></div>`).join("")}
  </dl>
</div>`;
}

/** Nadpis sekce s ryskou. */
export function hlavickaSekce(ryska, nadpis, perex = "") {
  return `
<div class="hlavicka-sekce">
  ${ryska ? `<p class="ryska">${h(ryska)}</p>` : ""}
  <h2>${h(nadpis)}</h2>
  ${perex ? `<p>${h(perex)}</p>` : ""}
</div>`;
}

/** Karta služby. */
export function kartaSluzba(ctx, sluzba) {
  const s = ctx.stranka;
  const kod = sluzba.fotky[0];
  return `
<a class="karta" href="${odkaz(s, `sluzby/${sluzba.id}.html`)}">
  ${kod ? `<div class="karta__foto">${fotkaKarta(s, kod, sluzba.nazev)}</div>` : ""}
  <div class="karta__telo">
    <h3>${h(sluzba.nazev)}</h3>
    <p>${h(sluzba.perex)}</p>
    <span class="karta__pata">Více o službě →</span>
  </div>
</a>`;
}

/** Karta realizace. */
export function kartaRealizace(ctx, r, sluzbyPodleId) {
  const s = ctx.stranka;
  const kod = r.fotky[0];
  const stitek = sluzbyPodleId[r.kategorie]?.zkratka ?? "";
  return `
<a class="karta" href="${odkaz(s, `realizace/${r.id}.html`)}" data-kategorie="${h(r.kategorie)}">
  <div class="karta__foto">
    ${stitek ? `<span class="karta__stitek">${h(stitek)}</span>` : ""}
    ${fotkaKarta(s, kod, r.nazev)}
  </div>
  <div class="karta__telo">
    <h3>${h(r.nazev)}</h3>
    <p>${h(r.misto)} · ${h(r.rok)}</p>
    <span class="karta__pata">Prohlédnout →</span>
  </div>
</a>`;
}

/** Galerie s lupou. */
export function galerie(ctx, kody, popis) {
  const s = ctx.stranka;
  if (!kody.length) return "";
  const dlazdice = kody.map((kod, i) => `
    <button type="button" data-lupa="${i}" aria-label="Zvětšit fotku ${i + 1} z ${kody.length}">
      ${fotkaKarta(s, kod, `${popis} — fotografie ${i + 1}`, { sizes: "(max-width: 56rem) 50vw, 320px" })}
    </button>`).join("");
  const plne = kody.map((kod, i) => `
    <template data-plna="${i}">${fotkaPlna(s, kod, `${popis} — fotografie ${i + 1}`, ctx.fotky, { lazy: false })}</template>`).join("");
  return `<div class="galerie" data-galerie>${dlazdice}</div>${plne}`;
}

/* Fotka, která drží místo videu, dokud nemáme jeho vlastní náhled. */
const PLAKAT_VIDEA = "10";

/** Místo pro video z montáže.
 *
 *  Co se ukáže, rozhoduje jedno políčko v datech (`texty.realizace.videoOdkaz`),
 *  aby se video dalo vyměnit v administraci bez zásahu do kódu:
 *   - prázdné políčko — v ukázce zůstane držené místo, na hotovém webu nic,
 *   - odkaz na YouTube — nejdřív jen fotka s tlačítkem; přehrávač se vloží
 *     teprve po kliknutí, takže dokud nikdo neklikne, na YouTube neodejde
 *     ani jeden požadavek,
 *   - nahraný soubor — vlastní přehrávač, který se taky nestahuje předem.
 */
export function videoBlok(ctx) {
  const t = ctx.texty.realizace;
  const v = rozpoznej(t.videoOdkaz);
  if (v.druh === "nic" && !ctx.ukazka) return "";

  const s = ctx.stranka;
  const plakat = `${koren(s)}assets/img/foto/${PLAKAT_VIDEA}-1200.webp`;
  let okno;

  if (v.druh === "youtube") {
    okno = `
      <a class="video__spust" href="${h(v.stranka)}" target="_blank" rel="noopener"
         data-video="${h(v.vlozeny)}">
        ${fotkaPlna(s, PLAKAT_VIDEA, "", ctx.fotky, { sizes: "(max-width: 56rem) 100vw, 900px" })}
        <span class="video__znak" aria-hidden="true"></span>
        <span class="video__text">Pustit video</span>
      </a>
      <p class="video__pod">Přehrávač z YouTube se načte teprve po kliknutí.</p>`;
  } else if (v.druh === "soubor") {
    const kam = v.venku ? v.soubor : `${koren(s)}assets/video/${v.soubor}`;
    okno = `
      <video class="video__prehravac" controls preload="none" playsinline poster="${h(plakat)}">
        <source src="${h(kam)}" type="${h(v.typ)}">
        <a href="${h(kam)}">Stáhnout video</a>
      </video>`;
  } else {
    okno = `
      <div class="video__misto">
        <span class="video__znak" aria-hidden="true"></span>
        <p>Místo pro video z montáže</p>
      </div>
      <p class="hlaska hlaska--ukazka">Tohle místo vidíte jen vy v ukázce — na hotovém
      webu by tu zatím nebylo nic. Jakmile pošlete video nebo odkaz na YouTube, objeví se
      právě tady; vložit odkaz jde v administraci v <strong>Textech na webu</strong>.</p>`;
  }

  return `
<section class="sekce sekce--tesna" id="video">
  <div class="obal">
    ${hlavickaSekce("Z montáže", t.videoNadpis, t.videoPopis)}
    <div class="video">${okno}</div>
  </div>
</section>`;
}

/** Výzva k poptávce na konci stránky. Nadpis i text jsou v datech
 *  (`texty.vyzva`), aby se daly přepsat v administraci; stránka si je
 *  může přebít vlastními. */
export function vyzva(ctx, { nadpis, text, kod = "29", cil = "kontakt.html" } = {}) {
  const s = ctx.stranka;
  const v = ctx.texty.vyzva;
  nadpis = nadpis ?? v.nadpis;
  text = text ?? v.text;
  return `
<section class="sekce vyzva">
  <div class="vyzva__foto">${fotkaKarta(s, kod, "", { sizes: "100vw" })}</div>
  <div class="obal vyzva__obsah">
    <div class="tabule odlesk vyzva__panel">
      <h2>${h(nadpis)}</h2>
      <p>${h(text)}</p>
      <div class="hero__akce">
        <a class="tl tl--hlavni" href="${odkaz(s, cil)}">Nezávazná poptávka</a>
        <a class="tl tl--obrys" href="tel:+420602224735">+420 602 224 735</a>
      </div>
    </div>
  </div>
</section>`;
}

/** Hvězdičkové hodnocení. Pro čtečku jedna věta, pro oko pět hvězd. */
export function hvezdy(kolik, { velke = false } = {}) {
  const n = Math.max(0, Math.min(5, Math.round(Number(kolik) || 0)));
  const kus = (i) => `<span class="hvezdy__kus${i <= n ? " je" : ""}" aria-hidden="true">★</span>`;
  return `<span class="hvezdy${velke ? " hvezdy--velke" : ""}" role="img" aria-label="${n} z 5 hvězdiček">`
    + [1, 2, 3, 4, 5].map(kus).join("") + `</span>`;
}

/** Karta jedné recenze. */
export function kartaRecenze(r, sluzbyPodleId = {}) {
  const sluzba = sluzbyPodleId[r.sluzba]?.nazev ?? "";
  const kde = [r.mesto, sluzba].filter(Boolean).map((x) => h(x)).join(" · ");
  return `
<figure class="recenze tabule">
  ${hvezdy(r.hodnoceni)}
  <blockquote><p>${h(r.text)}</p></blockquote>
  <figcaption>
    <strong>${h(r.jmeno)}</strong>
    ${kde ? `<span>${kde}</span>` : ""}
  </figcaption>
</figure>`;
}
