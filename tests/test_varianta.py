"""Brána na druhou adresu ukázky.

Michael 30. 11. 2026: „nasaď to vedle“. Ukázka proto stojí na dvou adresách,
které se liší jedinou věcí — úvodní obrazovkou:

* `/`         … hero s koláží z fotek od klientky,
* `/znacka/`  … hero bez fotek, se značkou klientky.

Není to druhá větev kódu, ale druhý build téhož zdroje:
`VARIANTA=znacka node build.mjs`. Co se tu drží:

1. Druhý build postaví celý web o patro níž a ten první nerozbije.
2. Varianta má hero se značkou, hlavní adresa koláž — ne naopak.
3. Varianta stojí sama na sobě (vlastní assets), aby šla proklikat.
4. Pruh nahoře na obou adresách říká, která je která, a vede na tu druhou;
   odkaz musí někam vést, ne do prázdna.
5. Překlep ve jménu varianty build zastaví, ať se nenasadí půlka webu.
6. Nasazení na Pages staví obě adresy — jinak by druhá tiše zmizela.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VEN = ROOT / "out" / "web"
VARIANTA = "znacka"


def sestav(varianta: str = "") -> None:
    prostredi = dict(os.environ)
    if varianta:
        prostredi["VARIANTA"] = varianta
    else:
        prostredi.pop("VARIANTA", None)
    hotovo = subprocess.run(
        ["node", "build.mjs"], cwd=ROOT, env=prostredi,
        capture_output=True, text=True, check=False,
    )
    assert hotovo.returncode == 0, f"sestavení spadlo: {hotovo.stderr[-400:]}"


@pytest.fixture(scope="module")
def obe() -> tuple[str, str]:
    """Hlavní web a varianta vedle něj. Pořadí je důležité: první build
    maže celé `out/web`, takže varianta musí jít až po něm."""
    sestav()
    sestav(VARIANTA)
    return (
        (VEN / "index.html").read_text(encoding="utf8"),
        (VEN / VARIANTA / "index.html").read_text(encoding="utf8"),
    )


def test_varianta_nerozbije_hlavni_adresu(obe: tuple[str, str]) -> None:
    hlavni, _ = obe
    assert "hero__foto--kolaz" in hlavni, (
        "na hlavní adrese zmizela koláž — druhý build asi přepsal první"
    )
    assert "hero--znak" not in hlavni, "značka se dostala na hlavní adresu"


def test_varianta_ma_hero_se_znackou(obe: tuple[str, str]) -> None:
    _, znacka = obe
    assert "hero--znak" in znacka, "varianta nemá hero se značkou"
    assert "hero__foto--kolaz" not in znacka, "ve variantě zůstala koláž z fotek"
    assert re.search(r'img src="[^"]*assets/img/znacka\.webp"', znacka), (
        "ve variantě není vidět značka klientky"
    )


def test_varianta_je_cely_web(obe: tuple[str, str]) -> None:
    """Klientka ji má proklikat, ne jen vidět jednu stránku."""
    vedle = VEN / VARIANTA
    assert (vedle / "assets" / "style.css").is_file(), "varianta nemá vlastní styl"
    for cesta in ("kontakt.html", "sluzby/index.html", "realizace/index.html",
                  "administrace/index.html"):
        assert (vedle / cesta).is_file(), f"ve variantě chybí {cesta}"
    hlavnich = len(list(VEN.rglob("*.html"))) - len(list(vedle.rglob("*.html")))
    assert hlavnich == len(list(vedle.rglob("*.html"))), (
        "varianta nemá stejný počet stránek jako hlavní adresa"
    )


def test_pruh_nahore_rozlisi_adresy(obe: tuple[str, str]) -> None:
    hlavni, znacka = obe

    def pruh(html: str) -> str:
        kus = re.search(r'<div class="pruh-ukazky">(.*?)</div>', html, re.S)
        assert kus, "nahoře chybí pruh ukázky"
        return kus.group(1)

    # první položka pruhu říká, kde člověk je; odkaz vede na tu druhou podobu
    assert pruh(hlavni).split("—")[1].strip().startswith("podoba s fotkami")
    assert pruh(znacka).split("—")[1].strip().startswith("podoba s logem")
    assert 'href="znacka/index.html"' in pruh(hlavni), (
        "z hlavní adresy není kam přejít na podobu s logem"
    )
    assert 'href="../index.html"' in pruh(znacka), (
        "z varianty není cesta zpátky na podobu s fotkami"
    )

    # odkaz na tu druhou podobu musí vést na existující soubor
    for html, odkud in ((hlavni, VEN), (znacka, VEN / VARIANTA)):
        cile = re.findall(r'<a href="([^"]+)"', pruh(html))
        assert cile, "pruh nikam nevede"
        for cil in cile:
            assert (odkud / cil).resolve().is_file(), f"odkaz {cil} nikam nevede"


def test_preklep_ve_variante_zastavi_build() -> None:
    prostredi = dict(os.environ, VARIANTA="znacak")
    hotovo = subprocess.run(
        ["node", "build.mjs"], cwd=ROOT, env=prostredi,
        capture_output=True, text=True, check=False,
    )
    assert hotovo.returncode != 0, "build s neznámou variantou měl spadnout"
    assert "znacak" in hotovo.stderr, "build neřekl, co je špatně"


def test_nasazeni_stavi_obe_adresy() -> None:
    """Kdyby se z pages.yml ztratil druhý build, druhá adresa tiše zmizí."""
    plan = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf8")
    assert f"VARIANTA={VARIANTA} node build.mjs" in plan, (
        "nasazení nestaví variantu — na Pages by zbyla jen jedna adresa"
    )
    assert plan.index("node build.mjs") < plan.index(f"VARIANTA={VARIANTA}"), (
        "varianta se staví dřív než hlavní web; ten by ji smazal"
    )
