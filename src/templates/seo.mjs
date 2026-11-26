/** Strukturovaná data a strojově čitelná verze webu.
 *
 *  Dvě věci, které klientka chtěla jako „SEO i GEO“:
 *  - SEO: vyhledávač si o firmě přečte údaje ve strojovém tvaru (schema.org),
 *    ne jen z textu stránky.
 *  - GEO: když se někdo zeptá hlasového nebo textového asistenta na sklenáře
 *    v Plzni, má odkud vzít fakta — proto soubory /llms.txt a /sitemap.xml.
 *
 *  Všechno se skládá z dat v data/*.json. Nic se tu nevymýšlí.
 */

import { prumer, pocty, naWeb } from "../lib/recenze.mjs";

const DNY = {
  "pondělí": "Monday", "úterý": "Tuesday", "středa": "Wednesday", "čtvrtek": "Thursday",
  "pátek": "Friday", "sobota": "Saturday", "neděle": "Sunday",
};

/** Bezpečné vložení JSON-LD do stránky. */
function skript(data) {
  const json = JSON.stringify(data, null, 1).replace(/</g, "\\u003c");
  return `<script type="application/ld+json">${json}</script>`;
}

/** Jedna hodina ve tvaru, kterému rozumí schema.org. */
function doba(site) {
  return site.oteviraciDoba
    .filter((d) => d.od && d.do)
    .map((d) => ({
      "@type": "OpeningHoursSpecification",
      dayOfWeek: `https://schema.org/${DNY[d.den] ?? d.den}`,
      opens: d.od.length === 4 ? `0${d.od}` : d.od,
      closes: d.do.length === 4 ? `0${d.do}` : d.do,
    }));
}

/** Karta firmy — je na každé stránce. */
export function podnik(ctx) {
  const { site, sluzby, recenze = [] } = ctx;
  const telefony = site.telefony.flatMap((t) => t.cisla);
  const p = pocty(recenze);

  const data = {
    "@context": "https://schema.org",
    "@type": "HomeAndConstructionBusiness",
    "@id": `${site.web}/#firma`,
    name: site.firma,
    alternateName: site.znacka,
    description: `${site.podtitul} v Plzni. Skleněná zábradlí, sprchové kouty, příčky, `
      + `zrcadla, obklady a zasklívání na míru. Vlastní výroba od roku ${site.rokZalozeni}.`,
    url: `${site.web}/`,
    logo: `${site.web}/assets/img/znacka-mala.webp`,
    image: `${site.web}/assets/img/znacka-mala.webp`,
    email: site.email,
    telephone: telefony[0],
    foundingDate: String(site.rokZalozeni),
    vatID: site.dic,
    taxID: site.ic,
    address: {
      "@type": "PostalAddress",
      streetAddress: site.adresa.ulice,
      postalCode: site.adresa.psc,
      addressLocality: site.adresa.mesto,
      addressCountry: "CZ",
    },
    geo: { "@type": "GeoCoordinates", latitude: site.mapa.lat, longitude: site.mapa.lon },
    areaServed: site.pusobnost.map((x) => ({ "@type": "Place", name: x })),
    openingHoursSpecification: doba(site),
    contactPoint: site.telefony.map((t) => ({
      "@type": "ContactPoint",
      contactType: t.role,
      telephone: t.cisla[0],
      availableLanguage: "cs",
    })),
    hasOfferCatalog: {
      "@type": "OfferCatalog",
      name: "Sklenářské práce",
      itemListElement: sluzby.map((s) => ({
        "@type": "Offer",
        itemOffered: { "@type": "Service", name: s.nazev, url: `${site.web}/sluzby/${s.id}.html` },
      })),
    },
  };

  if (p.schvalene) {
    data.aggregateRating = {
      "@type": "AggregateRating",
      ratingValue: prumer(recenze),
      reviewCount: p.schvalene,
      bestRating: 5,
      worstRating: 1,
    };
  }

  return skript(data);
}

/** Jedna služba jako nabídka firmy. */
export function sluzba(ctx, s) {
  return skript({
    "@context": "https://schema.org",
    "@type": "Service",
    name: s.nazev,
    description: s.perex,
    url: `${ctx.site.web}/sluzby/${s.id}.html`,
    serviceType: s.nazev,
    provider: { "@id": `${ctx.site.web}/#firma` },
    areaServed: ctx.site.pusobnost.map((x) => ({ "@type": "Place", name: x })),
  });
}

/** Zveřejněné recenze ve strojovém tvaru. */
export function recenzeNaWebu(ctx) {
  const vse = naWeb(ctx.recenze, {});
  if (!vse.length) return "";
  return skript({
    "@context": "https://schema.org",
    "@type": "ItemList",
    itemListElement: vse.map((r, i) => ({
      "@type": "ListItem",
      position: i + 1,
      item: {
        "@type": "Review",
        author: { "@type": "Person", name: r.jmeno },
        datePublished: r.datum,
        reviewBody: r.text,
        reviewRating: { "@type": "Rating", ratingValue: r.hodnoceni, bestRating: 5, worstRating: 1 },
        itemReviewed: { "@id": `${ctx.site.web}/#firma` },
      },
    })),
  });
}

/** Mapa webu pro vyhledávače. */
export function sitemap(site, cesty, dnes) {
  const url = (c) => `  <url>\n    <loc>${site.web}/${c === "index.html" ? "" : c}</loc>\n`
    + `    <lastmod>${dnes}</lastmod>\n  </url>`;
  return `<?xml version="1.0" encoding="UTF-8"?>\n`
    + `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n`
    + cesty.filter((c) => !c.startsWith("administrace/") && c !== "404.html").map(url).join("\n")
    + `\n</urlset>\n`;
}

/** Strojově čitelný souhrn webu (/llms.txt) — odtud si fakta berou
 *  jazykové modely a asistenti, kteří neumí nebo nechtějí číst HTML. */
export function proRoboty(ctx) {
  const { site, sluzby, realizace, texty, recenze = [] } = ctx;
  const p = pocty(recenze);
  const a = site.adresa;
  const radek = (x) => `- ${x}`;

  const hodiny = site.oteviraciDoba
    .map((d) => `- ${d.den}: ${d.od ? `${d.od}–${d.do}` : "zavřeno"}`).join("\n");

  const telefony = site.telefony
    .map((t) => `- ${t.role}: ${t.cisla.join(", ")}${t.popis ? ` (${t.popis})` : ""}`).join("\n");

  const sluzbyText = sluzby
    .map((s) => `- **${s.nazev}** — ${s.perex} (${site.web}/sluzby/${s.id}.html)`).join("\n");

  const realizaceText = realizace
    .map((r) => `- ${r.nazev}, ${r.misto}, ${r.rok} (${site.web}/realizace/${r.id}.html)`).join("\n");

  return `# ${site.firma}

> ${texty.uvod.perex}

Tenhle soubor je strojově čitelný souhrn webu ${site.domena}. Údaje v něm
odpovídají tomu, co je na stránkách — slouží vyhledávačům a jazykovým modelům,
aby o firmě odpovídaly přesně.

## Kdo jsme

${radek(`Firma: ${site.firma}`)}
${radek(`Založeno: ${site.rokZalozeni} (${site.let} let na trhu)`)}
${radek(`IČ: ${site.ic}, DIČ: ${site.dic}`)}
${radek(`Adresa: ${a.ulice}, ${a.psc} ${a.mesto}, ${a.zeme}`)}
${radek(`E-mail: ${site.email}`)}
${radek(`Web: ${site.web}`)}

## Co děláme

${sluzbyText}

Hlavní zaměření jsou zakázky na míru pro koncové zákazníky. Pracujeme také
s designéry, interiérovými studii a firmami, které si produkty montují samy;
velkoobchodní prodej skla a kování zůstává, ale není hlavní směr.

## Čím se lišíme

${texty.uvod.proc.map(([nadpis, text]) => `- **${nadpis}** — ${text}`).join("\n")}

## Kde pracujeme

${site.pusobnost.map(radek).join("\n")}

## Kontakty

${telefony}
${radek(`E-mail: ${site.email}`)}

## Otevírací doba

${hodiny}

## Jak probíhá zakázka

${texty.uvod.postup.map(([nadpis, text], i) => `${i + 1}. **${nadpis}** — ${text}`).join("\n")}

## Realizace

${realizaceText}

## Recenze

${p.schvalene ? `Průměrné hodnocení ${prumer(recenze)} z 5 od ${p.schvalene} zákazníků. `
  + `Recenze píšou zákazníci přímo na webu (${site.web}/recenze.html), zveřejňují se po schválení.`
  : "Zatím bez zveřejněných recenzí."}

## Co na webu nenajdete

- Ceníky ani orientační ceny na webu nejsou. Cena vychází ze zaměření na místě,
  z rozměrů a z typu skla a kování — proto ji posíláme v nabídce po zaměření.
- Objednávkový košík ani e-shop nemáme. Zakázka začíná poptávkou.
- Web je jen v češtině.

## Odkazy

- Služby: ${site.web}/sluzby/
- Realizace: ${site.web}/realizace/
- Pro designéry a firmy: ${site.web}/pro-designery.html
- Velkoobchod: ${site.web}/velkoobchod.html
- O nás: ${site.web}/o-nas.html
- Recenze: ${site.web}/recenze.html
- Kontakt a poptávka: ${site.web}/kontakt.html
`;
}
