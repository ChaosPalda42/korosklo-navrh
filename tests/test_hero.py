"""Brána na úvodní obrazovku.

Klientce se nelíbila úvodní fotka. Místo jedné fotky je na úvodní stránce
koláž z několika — a protože všechny fotky od klientky jsou z mobilu na
výšku, stojí koláž *vedle* textu, ne pod ním: ve vysoké dlaždici se fotka
na výšku skoro neořezává.

Co se tu drží:
1. Na úvodní stránce je koláž a kódy fotek v ní jsou z dat, ne z kódu.
2. Koláž stojí vedle textu (`hero--pul`) — tohle je rozhodnutí, ne náhoda.
3. Kdyby se koláž v datech vyprázdnila, hero se vrátí k jedné fotce a nic
   se nerozbije.
4. Dlaždice se načítají rovnou (jsou nad ohybem), ale v několika velikostech,
   ať mobil netáhne fotky pro velkou obrazovku.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ZNAMKA = "<<<JSON>>>"


def texty() -> dict:
    return json.loads((ROOT / "data" / "texty.json").read_text(encoding="utf8"))


@pytest.fixture(scope="module")
def uvodni() -> str:
    hotovo = subprocess.run(
        ["node", "build.mjs"], cwd=ROOT, capture_output=True, text=True, check=False,
    )
    assert hotovo.returncode == 0, f"sestavení spadlo: {hotovo.stderr[-400:]}"
    return (ROOT / "out" / "web" / "index.html").read_text(encoding="utf8")


def hero_html(uvodni: str) -> str:
    """Kus HTML od začátku hera po konec jeho pozadí."""
    zacatek = uvodni.find('<section class="hero')
    assert zacatek >= 0, "na úvodní stránce není hero"
    konec = uvodni.find('<div class="obal hero__obsah"', zacatek)
    assert konec > zacatek, "hero nemá obsah"
    return uvodni[zacatek:konec]


def bez_kolaze() -> bool:
    """Varianty hera bez koláže (třeba zkouška se značkou) tyhle brány minou."""
    return not texty()["uvod"]["kolaz"]


@pytest.mark.skipif(bez_kolaze(), reason="úvodní hero zrovna není koláž")
def test_uvodni_stranka_ma_kolaz(uvodni: str) -> None:
    kody = texty()["uvod"]["kolaz"]
    cast = hero_html(uvodni)
    assert "hero__foto--kolaz" in cast, "úvodní hero není koláž"
    assert cast.count('class="hero__dilek"') == len(kody), (
        f"dlaždic není tolik, kolik je kódů v datech ({len(kody)})"
    )


def test_fotky_v_kolazi_jsou_z_dat(uvodni: str) -> None:
    cast = hero_html(uvodni)
    for kod in texty()["uvod"]["kolaz"]:
        assert re.search(rf"foto/{kod}-\d+\.webp\b", cast), (
            f"fotka {kod} z dat v koláži chybí — kódy se asi píšou v kódu"
        )


@pytest.mark.skipif(bez_kolaze(), reason="úvodní hero zrovna není koláž")
def test_kolaz_stoji_vedle_textu(uvodni: str) -> None:
    """Rozhodnutí z 30. 11. 2026: fotky na výšku patří vedle textu."""
    assert "hero--pul" in hero_html(uvodni), (
        "koláž se vrátila pod text; fotky na výšku se tam ořežou na pruh"
    )
    styl = (ROOT / "src" / "assets" / "style.css").read_text(encoding="utf8")
    assert ".hero--pul" in styl, "třída hero--pul nemá styl"


@pytest.mark.skipif(bez_kolaze(), reason="úvodní hero zrovna není koláž")
def test_dlazdice_se_nacitaji_v_nekolika_velikostech(uvodni: str) -> None:
    cast = hero_html(uvodni)
    assert 'loading="lazy"' not in cast, (
        "dlaždice nad ohybem se nemají odkládat — stránka by naskakovala"
    )
    assert cast.count("srcset") >= len(texty()["uvod"]["kolaz"]), (
        "dlaždice nemají srcset; mobil by stahoval fotky pro velkou obrazovku"
    )


def test_bez_kolaze_zbyde_jedna_fotka() -> None:
    """Prázdné pole v datech vrátí hero k jedné fotce (`uvod.fotka`)."""
    skript = """
      import { hero } from %(sablona)s;
      import { readFileSync } from "node:fs";
      const fotky = JSON.parse(readFileSync(%(fotky)s, "utf8"));
      const html = hero({ stranka: "index.html", fotky }, {
        kod: "35", kody: [], nadpis: "Nadpis", perex: "Perex", pul: true,
      });
      process.stdout.write(%(znamka)s + JSON.stringify(html));
    """ % {
        "sablona": json.dumps((ROOT / "src" / "templates" / "casti.mjs").as_posix()),
        "fotky": json.dumps((ROOT / "data" / "fotky.json").as_posix()),
        "znamka": json.dumps(ZNAMKA),
    }
    hotovo = subprocess.run(
        ["node", "--input-type=module", "-e", skript],
        capture_output=True, text=True, cwd=ROOT, timeout=60, check=False,
    )
    assert hotovo.returncode == 0, "node selhal:\n" + hotovo.stderr.strip()[:1500]
    html = json.loads(hotovo.stdout[hotovo.stdout.rfind(ZNAMKA) + len(ZNAMKA):])
    assert "hero__foto--kolaz" not in html and "hero--pul" not in html, (
        "bez kódů v koláži nemá zbýt mřížka ani půlené hero"
    )
    assert re.search(r"foto/35-\d+\.webp", html), "nezbyla ani jedna fotka"
