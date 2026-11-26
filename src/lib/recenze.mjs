/** Recenze od návštěvníků: kontrola formuláře, schvalování, průměr a výpis.
 *  Recenze = { id, jmeno, mesto, hodnoceni, text, datum, sluzba, stav }.
 *  Modul nic neimportuje, nikam nesahá a nic nemutuje. */

const STAVY = ["nova", "schvalena", "skryta"];

/** Ořeže bílé znaky; null/undefined/neznačný typ -> "". */
function orez(v) {
  return typeof v === "string" ? v.trim() : "";
}

/** Hodnocení jako celé číslo 1–5, jinak null. Přijme číslo i řetězec s číslem. */
function cisloHodnoceni(h) {
  if (typeof h === "number" || typeof h === "string") {
    const n = Number(h);
    if (Number.isInteger(n) && n >= 1 && n <= 5) return n;
  }
  return null;
}

/** Normalizace pro hledání: bez diakritiky, malá písmena. */
function bezDiakritiky(s) {
  return s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
}

/** Kontrola formuláře návštěvníka.
 *  Vrací { ok, chyby, recenze }; recenze je null, když ok === false. */
export function zkontroluj(vstup, volby) {
  const v = vstup && typeof vstup === "object" ? vstup : {};
  const o = volby && typeof volby === "object" ? volby : {};
  const chyby = {};

  const jmeno = orez(v.jmeno);
  if (jmeno === "") {
    chyby.jmeno = "Zadejte prosím své jméno.";
  } else if (jmeno.length > 60) {
    chyby.jmeno = "Jméno může mít nejvýše 60 znaků.";
  }

  const hodnoceni = cisloHodnoceni(v.hodnoceni);
  if (hodnoceni === null) {
    chyby.hodnoceni = "Hodnocení zvolte hvězdami, celé číslo od 1 do 5.";
  }

  const text = orez(v.text);
  if (text.length < 10) {
    chyby.text = "Recenze musí mít alespoň 10 znaků.";
  } else if (text.length > 1500) {
    chyby.text = "Recenze může mít nejvýše 1500 znaků.";
  }

  const mesto = orez(v.mesto);
  if (mesto.length > 60) {
    chyby.mesto = "Město může mít nejvýše 60 znaků.";
  }

  if (v.souhlas !== true) {
    chyby.souhlas = "Bez souhlasu se zpracováním údajů recenzi nepošleme.";
  }

  const ok = Object.keys(chyby).length === 0;
  if (!ok) return { ok, chyby, recenze: null };

  const recenze = {
    id: String(o.id ?? ""),
    jmeno: jmeno.replace(/\s+/g, " "),
    mesto,
    hodnoceni,
    text,
    datum: String(o.dnes ?? ""),
    sluzba: orez(v.sluzba),
    stav: "nova",
  };
  return { ok, chyby, recenze };
}

/** Průměr hodnocení jen schválených recenzí, zaokrouhlený na jedno
 *  desetinné místo. Žádná schválená, prázdné pole nebo nepole -> 0. */
export function prumer(recenze) {
  if (!Array.isArray(recenze)) return 0;
  const schvalene = recenze.filter((r) => r && r.stav === "schvalena");
  if (schvalene.length === 0) return 0;
  const soucet = schvalene.reduce((s, r) => s + r.hodnoceni, 0);
  return Math.round((soucet / schvalene.length) * 10) / 10;
}

/** Počty recenzí podle stavu a rozložení hvězd jen u schválených. */
export function pocty(recenze) {
  const hvezdy = { "1": 0, "2": 0, "3": 0, "4": 0, "5": 0 };
  if (!Array.isArray(recenze)) {
    return { celkem: 0, nove: 0, schvalene: 0, skryte: 0, hvezdy };
  }
  let nove = 0;
  let schvalene = 0;
  let skryte = 0;
  for (const r of recenze) {
    if (!r) continue;
    if (r.stav === "nova") nove += 1;
    else if (r.stav === "schvalena") {
      schvalene += 1;
      const klic = String(r.hodnoceni);
      if (klic in hvezdy) hvezdy[klic] += 1;
    } else if (r.stav === "skryta") skryte += 1;
  }
  return { celkem: recenze.length, nove, schvalene, skryte, hvezdy };
}

/** Co se ukáže na webu: jen schválené, od nejnovějšího data, recenze bez
 *  data na konci, stejné datum si drží pořadí vstupu. `volby.limit` (kladné
 *  celé číslo) seznam zkrátí; 0 nebo chybí znamená všechny. */
export function naWeb(recenze, volby) {
  if (!Array.isArray(recenze)) return [];
  const o = volby && typeof volby === "object" ? volby : {};
  const seřazené = recenze
    .filter((r) => r && r.stav === "schvalena")
    .sort((a, b) => {
      const da = typeof a.datum === "string" ? a.datum : "";
      const db = typeof b.datum === "string" ? b.datum : "";
      if (da === db) return 0;
      if (da === "") return 1;
      if (db === "") return -1;
      return da < db ? 1 : -1;
    });
  const limit = o.limit;
  if (typeof limit === "number" && Number.isInteger(limit) && limit > 0) {
    return seřazené.slice(0, limit);
  }
  return seřazené;
}

/** Nové pole, kde recenze s `id` má nový `stav`; změněná recenze je nový
 *  objekt, ostatní zůstávají původní. Neznámý stav -> Error. */
export function zmenStav(recenze, id, stav) {
  if (!STAVY.includes(stav)) {
    throw new Error(`Neznámý stav recenze: ${String(stav)}`);
  }
  if (!Array.isArray(recenze)) return [];
  return recenze.map((r) =>
    r && r.id === id ? { ...r, stav } : r
  );
}

/** Hledání v jmenu, městě a textu bez ohledu na velikost písmen a diakritiku.
 *  Prázdný nebo chybějící dotaz vrátí nové pole se všemi prvky. */
export function filtruj(recenze, dotaz) {
  if (!Array.isArray(recenze)) return [];
  const dotazN = bezDiakritiky(orez(dotaz));
  if (dotazN === "") return recenze.slice();
  return recenze.filter((r) => {
    if (!r) return false;
    return (
      bezDiakritiky(orez(r.jmeno)).includes(dotazN) ||
      bezDiakritiky(orez(r.mesto)).includes(dotazN) ||
      bezDiakritiky(orez(r.text)).includes(dotazN)
    );
  });
}
