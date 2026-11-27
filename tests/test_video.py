"""Brána na místo pro video z montáže.

Klientka se ptala, jestli se video z velké montáže hodí na web. Místo pro něj
je na stránce Realizace a drží tři slíby:

1. Dokud odkaz na video chybí, na webu nic není — v ukázce zůstane jen držené
   místo, aby klientka viděla kam video půjde.
2. Přehrávač z YouTube se vloží teprve po kliknutí. V hotovém HTML proto nesmí
   být žádný `<iframe>` ani adresa YouTube — jinak by stránka načítala cizí
   kód každému, kdo na ni přijde.
3. Nahraný soubor se nestahuje předem (`preload="none"`).

Nic se tu neopisuje ze šablony: blok se opravdu vykreslí (v Node) ve všech
stavech a hledá se v hotovém HTML.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ZNAMKA = "<<<JSON>>>"

# ----------------------------------------------------- vykreslení v Node


def vykresli(odkaz: str, *, ukazka: bool = True) -> str:
    """Vrátí HTML bloku s videem pro daný obsah políčka `videoOdkaz`."""
    skript = """
      import { videoBlok } from %(sablona)s;
      import { readFileSync } from "node:fs";
      const fotky = JSON.parse(readFileSync(%(fotky)s, "utf8"));
      const texty = JSON.parse(readFileSync(%(texty)s, "utf8"));
      texty.realizace.videoOdkaz = %(odkaz)s;
      const html = videoBlok({
        stranka: "realizace/index.html", texty, fotky, ukazka: %(ukazka)s,
      });
      process.stdout.write(%(znamka)s + JSON.stringify(html));
    """ % {
        "sablona": json.dumps((ROOT / "src" / "templates" / "casti.mjs").as_posix()),
        "fotky": json.dumps((ROOT / "data" / "fotky.json").as_posix()),
        "texty": json.dumps((ROOT / "data" / "texty.json").as_posix()),
        "odkaz": json.dumps(odkaz),
        "ukazka": "true" if ukazka else "false",
        "znamka": json.dumps(ZNAMKA),
    }
    hotovo = subprocess.run(
        ["node", "--input-type=module", "-e", skript],
        capture_output=True, text=True, cwd=ROOT, timeout=60, check=False,
    )
    assert hotovo.returncode == 0, "node selhal:\n" + hotovo.stderr.strip()[:1500]
    at = hotovo.stdout.rfind(ZNAMKA)
    assert at >= 0, f"šablona nevrátila HTML; stdout={hotovo.stdout[:400]!r}"
    return json.loads(hotovo.stdout[at + len(ZNAMKA):])


# ------------------------------------------------- co se pozná za odkaz

ODKAZY = [
    ("", "nic"),
    ("   ", "nic"),
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "youtube"),
    ("https://youtu.be/dQw4w9WgXcQ?t=12", "youtube"),
    ("https://www.youtube.com/shorts/abc123defg", "youtube"),
    ("https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ", "youtube"),
    ("montaz-jerab.mp4", "soubor"),
    ("https://cdn.priklad.cz/montaz.webm", "soubor"),
    ("nesmysl", "nic"),
    ("https://korosklo.cz/nase-prace/", "nic"),
]


@pytest.mark.parametrize("odkaz,druh", ODKAZY, ids=[o or "prázdné" for o, _ in ODKAZY])
def test_rozpoznani_odkazu(odkaz: str, druh: str) -> None:
    from tests.jsmod import run_js

    nalez = run_js("video.mjs", "out(m.rozpoznej(A.odkaz).druh);", args={"odkaz": odkaz})
    assert nalez == druh, f"{odkaz!r} se pozná jako {nalez!r}, čekáme {druh!r}"


# ------------------------------------------------------------- tři stavy


def test_bez_odkazu_na_ostrem_webu_nic_neni() -> None:
    assert vykresli("", ukazka=False).strip() == "", (
        "bez videa se na hotovém webu nesmí ukázat prázdné místo"
    )


def test_bez_odkazu_drzi_v_ukazce_misto() -> None:
    html = vykresli("", ukazka=True)
    assert "Místo pro video" in html, "v ukázce chybí držené místo pro video"
    assert "hlaska--ukazka" in html, "u drženého místa chybí vysvětlení, že je to ukázka"
    assert "<iframe" not in html and "<video" not in html, (
        "držené místo nesmí nic přehrávat"
    )


def test_youtube_se_nenacita_dokud_nikdo_neklikne() -> None:
    html = vykresli("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert "<iframe" not in html, (
        "přehrávač je v HTML hned — stránka by načítala YouTube každému návštěvníkovi"
    )
    assert 'data-video="https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ' in html, (
        "chybí adresa přehrávače bez cookies pro kliknutí"
    )
    assert 'href="https://www.youtube.com/watch?v=dQw4w9WgXcQ"' in html, (
        "bez skriptu nemá odkaz kam vést"
    )
    assert "ytimg" not in html and "i.ytimg" not in html, (
        "náhled se tahá z YouTube — plakát má být naše fotka"
    )


def test_nahrany_soubor_se_nestahuje_predem() -> None:
    html = vykresli("montaz-jerab.mp4")
    assert "<video" in html and "controls" in html, "chybí přehrávač souboru"
    assert 'preload="none"' in html, "video by se stahovalo i tomu, kdo ho nepustí"
    assert "assets/video/montaz-jerab.mp4" in html, "přehrávač nemíří na nahraný soubor"
    assert "<iframe" not in html, "soubor se nemá přehrávat cizím přehrávačem"


def test_soubor_z_ciziho_serveru_se_neprefixuje() -> None:
    html = vykresli("https://cdn.priklad.cz/montaz.webm")
    assert 'src="https://cdn.priklad.cz/montaz.webm"' in html
    assert "assets/video/https" not in html


# --------------------------------------------- jak to vypadá v hotovém webu


@pytest.fixture(scope="module")
def web() -> Path:
    hotovo = subprocess.run(
        ["node", "build.mjs"], cwd=ROOT, capture_output=True, text=True, check=False,
    )
    assert hotovo.returncode == 0, f"sestavení spadlo: {hotovo.stderr[-400:]}"
    return ROOT / "out" / "web"


def test_misto_pro_video_je_na_realizacich(web: Path) -> None:
    html = (web / "realizace" / "index.html").read_text(encoding="utf8")
    assert 'id="video"' in html, "na stránce Realizace není místo pro video"
    texty = json.loads((ROOT / "data" / "texty.json").read_text(encoding="utf8"))
    assert texty["realizace"]["videoNadpis"] in html, "nadpis nad videem není z dat"


def test_nikde_na_webu_neni_cizi_prehravac(web: Path) -> None:
    """Dokud odkaz na video nedorazil, nesmí být na webu ani zmínka o YouTube."""
    texty = json.loads((ROOT / "data" / "texty.json").read_text(encoding="utf8"))
    if texty["realizace"]["videoOdkaz"].strip():
        pytest.skip("video už je vložené — tuhle podmínku hlídá test o kliknutí")
    nalezy = []
    for stranka in sorted(web.rglob("*.html")):
        obsah = stranka.read_text(encoding="utf8")
        if "<iframe" in obsah or re.search(r"youtube\.com|youtu\.be|ytimg", obsah):
            nalezy.append(stranka.relative_to(web).as_posix())
    assert not nalezy, f"cizí přehrávač nebo adresa YouTube na stránkách: {nalezy}"


def test_odkaz_na_video_se_da_vlozit_v_administraci(web: Path) -> None:
    html = (web / "administrace" / "texty.html").read_text(encoding="utf8")
    assert "realizace.videoOdkaz" in html, (
        "v administraci není políčko na odkaz na video — slib klientce by neplatil"
    )


def test_skript_webu_zadnou_cizi_adresu_nezna() -> None:
    """Adresa přehrávače přichází z dat, ne z kódu — v JS nesmí být napsaná."""
    skript = (ROOT / "src" / "assets" / "web.js").read_text(encoding="utf8")
    assert not re.search(r"youtube\.com|youtu\.be|ytimg", skript), (
        "adresa YouTube patří do dat, ne do skriptu"
    )
    assert 'createElement("iframe")' in skript, (
        "přehrávač se nevkládá po kliknutí — kde je pak?"
    )
