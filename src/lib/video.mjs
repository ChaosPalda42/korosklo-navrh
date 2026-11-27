/** Co je v políčku pro video.
 *
 *  Na webu je jedno políčko (`texty.realizace.videoOdkaz`), do kterého se
 *  vloží odkaz na YouTube nebo název nahraného souboru. Co z toho vznikne,
 *  rozhoduje tenhle modul — staví se podle něj web a tentýž kód čte brána,
 *  ať nejsou dvě pravidla.
 */

/* Kód videa na YouTube: písmena, číslice, pomlčka, podtržítko. */
const KOD = /^[\w-]{6,20}$/;

/* Nahraný soubor poznáme po příponě. */
const SOUBOR = /\.(mp4|webm|mov|m4v)$/i;

const TYPY = { mp4: "video/mp4", m4v: "video/mp4", webm: "video/webm", mov: "video/quicktime" };

/** Vytáhne z odkazu na YouTube kód videa; jinak vrátí prázdný řetězec. */
function kodYoutube(text) {
  let adresa;
  try {
    adresa = new URL(text);
  } catch {
    return "";
  }
  const host = adresa.hostname.replace(/^www\./, "").replace(/^m\./, "");
  if (host === "youtu.be") return adresa.pathname.slice(1).split("/")[0];
  if (host !== "youtube.com" && host !== "youtube-nocookie.com") return "";
  if (adresa.pathname === "/watch") return adresa.searchParams.get("v") ?? "";
  const kus = adresa.pathname.match(/^\/(?:embed|shorts|live|v)\/([^/?]+)/);
  return kus ? kus[1] : "";
}

/** Rozpozná, co se s odkazem dá udělat.
 *
 *  `nic`     — políčko je prázdné nebo tomu, co v něm je, nerozumíme,
 *  `youtube` — máme kód videa; `vlozeny` je přehrávač bez cookies,
 *              `stranka` je obyčejný odkaz pro případ, že nejede skript,
 *  `soubor`  — video je soubor; `venku` říká, že leží na cizí adrese.
 */
export function rozpoznej(odkaz) {
  const text = String(odkaz ?? "").trim();
  if (!text) return { druh: "nic" };

  const kod = kodYoutube(text);
  if (kod && KOD.test(kod)) {
    return {
      druh: "youtube",
      kod,
      vlozeny: `https://www.youtube-nocookie.com/embed/${kod}?rel=0&autoplay=1`,
      stranka: `https://www.youtube.com/watch?v=${kod}`,
    };
  }

  if (SOUBOR.test(text)) {
    const venku = /^https?:\/\//i.test(text);
    const soubor = venku ? text : text.replace(/^[./]+/, "");
    return { druh: "soubor", soubor, venku, typ: TYPY[soubor.split(".").pop().toLowerCase()] };
  }

  return { druh: "nic", nerozpoznano: text };
}
