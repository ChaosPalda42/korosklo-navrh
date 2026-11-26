"""Brána na CSS, které prohlížeč tiše zahodí.

`clamp(1.5rem,1rem+2vw,2.5rem)` vypadá správně, ale `+` bez mezer kolem sebe
je v CSS neplatný — prohlížeč zahodí celou deklaraci a nic neřekne. Takhle
zmizelo odsazení poptávkového formuláře a pole seděla na rámu.

Kontroluje se CSS i `style="…"` v šablonách.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# clamp(), calc(), min(), max() — i s vnořenými závorkami
FUNKCE = re.compile(r"\b(?:clamp|calc|min|max)\(")

# sčítání bez mezery kolem znaménka: „1rem+2vw", „1rem +2vw", „1rem+ 2vw"
SOUCET = re.compile(r"(?:[\w%)]\+|\+[\w.(])")
# odčítání bez mezer; „--" je název vlastní vlastnosti, ne mínus
ROZDIL = re.compile(r"(?<!-)[\w%)]-(?=[\d.])")


def soubory() -> list[Path]:
    src = ROOT / "src"
    return sorted(
        [*src.rglob("*.css"), *src.rglob("*.mjs"), *src.rglob("*.js")]
    )


def vyrazy(obsah: str) -> list[str]:
    """Vytáhne obsah každé matematické funkce i s vnořenými závorkami."""
    ven = []
    for zacatek in FUNKCE.finditer(obsah):
        hloubka = 0
        for i in range(zacatek.end() - 1, len(obsah)):
            if obsah[i] == "(":
                hloubka += 1
            elif obsah[i] == ")":
                hloubka -= 1
                if hloubka == 0:
                    ven.append(obsah[zacatek.end():i])
                    break
    return ven


@pytest.mark.parametrize("soubor", soubory(), ids=lambda p: p.name)
def test_matematika_v_css_ma_mezery_kolem_znamenka(soubor: Path) -> None:
    for vyraz in vyrazy(soubor.read_text(encoding="utf8")):
        for vzor, co in ((SOUCET, "+"), (ROZDIL, "-")):
            assert not vzor.search(vyraz), (
                f"{soubor.relative_to(ROOT)}: v `{vyraz.strip()}` chybí mezery "
                f"kolem `{co}` — prohlížeč takovou deklaraci zahodí celou"
            )
