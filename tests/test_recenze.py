"""Akceptační test C-010 — src/lib/recenze.mjs (recenze od návštěvníků)."""
from __future__ import annotations

import pytest

DNES = "2026-11-26"

POLE_RECENZE = {"id", "jmeno", "mesto", "hodnoceni", "text", "datum", "sluzba", "stav"}

DOST_DLOUHY = "Montáž proběhla v klidu a sklo sedí přesně."


def vstup(**zmeny):
    zaklad = {
        "jmeno": "Jana Nováková",
        "mesto": "Plzeň",
        "hodnoceni": 5,
        "text": DOST_DLOUHY,
        "sluzba": "zabradli",
        "souhlas": True,
    }
    zaklad.update(zmeny)
    return zaklad


def sada():
    """Pět recenzí v různých stavech; datum schválně ne v pořadí."""
    return [
        {"id": "R-1", "jmeno": "Jana Nováková", "mesto": "Plzeň", "hodnoceni": 5,
         "text": "Zábradlí drží a vypadá skvěle.", "datum": "2026-10-02",
         "sluzba": "zabradli", "stav": "schvalena"},
        {"id": "R-2", "jmeno": "Petr Doležal", "mesto": "Rokycany", "hodnoceni": 4,
         "text": "Sprchový kout na míru, sedlo to na milimetr.", "datum": "2026-11-05",
         "sluzba": "sprchove-kouty", "stav": "schvalena"},
        {"id": "R-3", "jmeno": "Marie Šťastná", "mesto": "Plzeň", "hodnoceni": 2,
         "text": "Čekala jsem rychlejší termín.", "datum": "2026-11-20",
         "sluzba": "", "stav": "nova"},
        {"id": "R-4", "jmeno": "Karel Dvořák", "mesto": "Klatovy", "hodnoceni": 5,
         "text": "Zasklená pergola, perfektní práce.", "datum": "2026-11-05",
         "sluzba": "pergoly", "stav": "schvalena"},
        {"id": "R-5", "jmeno": "Anonym", "mesto": "", "hodnoceni": 1,
         "text": "Nesmyslná recenze od konkurence.", "datum": "2026-09-01",
         "sluzba": "", "stav": "skryta"},
    ]


@pytest.fixture()
def js():
    from tests.jsmod import run_js

    def call(body, **args):
        return run_js("recenze.mjs", body, args=args)

    return call


@pytest.fixture()
def zkontroluj(js):
    def call(vstupni, volby=None):
        return js("out(m.zkontroluj(A.v, A.volby));", v=vstupni, volby=volby or {})

    return call


# ----------------------------------------------------------- zkontroluj: ok

def test_spravne_vyplnena_recenze_projde(zkontroluj):
    v = zkontroluj(vstup())
    assert v["ok"] is True
    assert v["chyby"] == {}
    assert v["recenze"] is not None


def test_recenze_ma_presne_dana_pole(zkontroluj):
    r = zkontroluj(vstup(), {"dnes": DNES, "id": "R-9"})["recenze"]
    assert set(r.keys()) == POLE_RECENZE


def test_nova_recenze_ceka_na_schvaleni(zkontroluj):
    assert zkontroluj(vstup())["recenze"]["stav"] == "nova"


def test_datum_a_id_se_berou_z_voleb(zkontroluj):
    r = zkontroluj(vstup(), {"dnes": DNES, "id": "R-9"})["recenze"]
    assert r["datum"] == DNES
    assert r["id"] == "R-9"


def test_bez_voleb_je_datum_i_id_prazdne(zkontroluj):
    r = zkontroluj(vstup())["recenze"]
    assert r["datum"] == ""
    assert r["id"] == ""


def test_hodnoceni_je_cislo_i_kdyz_prislo_jako_retezec(zkontroluj):
    r = zkontroluj(vstup(hodnoceni="4"))["recenze"]
    assert r["hodnoceni"] == 4
    assert isinstance(r["hodnoceni"], int)


def test_jmeno_a_text_se_orezou(zkontroluj):
    r = zkontroluj(vstup(jmeno="  Jana Nováková  ", text=f"  {DOST_DLOUHY}  "))["recenze"]
    assert r["jmeno"] == "Jana Nováková"
    assert r["text"] == DOST_DLOUHY


def test_vnitrni_mezery_ve_jmenu_se_srovnaji(zkontroluj):
    r = zkontroluj(vstup(jmeno="Jana    Nováková"))["recenze"]
    assert r["jmeno"] == "Jana Nováková"


def test_vnitrek_textu_se_nemeni(zkontroluj):
    psani = "První řádek.\n\nDruhý řádek — a  dvě mezery."
    r = zkontroluj(vstup(text=psani))["recenze"]
    assert r["text"] == psani


def test_chybejici_mesto_a_sluzba_jsou_prazdny_retezec(zkontroluj):
    v = vstup()
    del v["mesto"]
    del v["sluzba"]
    r = zkontroluj(v)["recenze"]
    assert r["mesto"] == ""
    assert r["sluzba"] == ""


def test_zkontroluj_nemeni_vstup(js):
    stejny = js(
        "const v = A.v; m.zkontroluj(v, {dnes: A.dnes, id: 'R-1'});"
        " out(JSON.stringify(v) === JSON.stringify(A.v2));",
        v=vstup(jmeno="  Jana  "), v2=vstup(jmeno="  Jana  "), dnes=DNES,
    )
    assert stejny is True


# -------------------------------------------------------- zkontroluj: chyby

@pytest.mark.parametrize("jmeno", ["", "   ", None])
def test_bez_jmena_to_neprojde(zkontroluj, jmeno):
    v = zkontroluj(vstup(jmeno=jmeno))
    assert v["ok"] is False
    assert v["recenze"] is None
    assert "jmén" in v["chyby"]["jmeno"].lower()


def test_moc_dlouhe_jmeno_neprojde(zkontroluj):
    v = zkontroluj(vstup(jmeno="N" * 61))
    assert v["ok"] is False
    assert "60" in v["chyby"]["jmeno"]


def test_jmeno_na_hranici_projde(zkontroluj):
    assert zkontroluj(vstup(jmeno="N" * 60))["ok"] is True


@pytest.mark.parametrize("hodnoceni", [0, 6, 2.5, "", None, "ctyri", -1, 10])
def test_spatne_hodnoceni_neprojde(zkontroluj, hodnoceni):
    v = zkontroluj(vstup(hodnoceni=hodnoceni))
    assert v["ok"] is False
    assert "hvězd" in v["chyby"]["hodnoceni"].lower()


@pytest.mark.parametrize("hodnoceni", [1, 2, 3, 4, 5, "1", "5"])
def test_hodnoceni_jedna_az_pet_projde(zkontroluj, hodnoceni):
    assert zkontroluj(vstup(hodnoceni=hodnoceni))["ok"] is True


def test_kratky_text_neprojde(zkontroluj):
    v = zkontroluj(vstup(text="Super."))
    assert v["ok"] is False
    assert "10" in v["chyby"]["text"]


def test_text_na_hranici_projde(zkontroluj):
    assert zkontroluj(vstup(text="A" * 10))["ok"] is True


def test_text_z_mezer_neprojde(zkontroluj):
    assert zkontroluj(vstup(text="            "))["ok"] is False


def test_moc_dlouhy_text_neprojde(zkontroluj):
    v = zkontroluj(vstup(text="A" * 1501))
    assert v["ok"] is False
    assert "1500" in v["chyby"]["text"]


def test_text_na_horni_hranici_projde(zkontroluj):
    assert zkontroluj(vstup(text="A" * 1500))["ok"] is True


def test_moc_dlouhe_mesto_neprojde(zkontroluj):
    v = zkontroluj(vstup(mesto="M" * 61))
    assert v["ok"] is False
    assert "60" in v["chyby"]["mesto"]


@pytest.mark.parametrize("souhlas", [False, None, "ano", 1, 0])
def test_bez_souhlasu_to_neprojde(zkontroluj, souhlas):
    v = zkontroluj(vstup(souhlas=souhlas))
    assert v["ok"] is False
    assert "souhlas" in v["chyby"]["souhlas"].lower()


def test_spravna_pole_nejsou_v_chybach(zkontroluj):
    v = zkontroluj(vstup(jmeno=""))
    assert set(v["chyby"]) == {"jmeno"}


def test_vsechno_spatne_da_vsechny_chyby(zkontroluj):
    v = zkontroluj(vstup(jmeno="", hodnoceni=9, text="krátce", mesto="M" * 61, souhlas=False))
    assert set(v["chyby"]) == {"jmeno", "hodnoceni", "text", "mesto", "souhlas"}


def test_chyby_jsou_ceske_vety(zkontroluj):
    chyby = zkontroluj(vstup(jmeno="", hodnoceni=9, text="krátce", souhlas=False))["chyby"]
    for zprava in chyby.values():
        assert len(zprava) > 10
        assert zprava[0] == zprava[0].upper()


# ------------------------------------------------------------------ prumer

def test_prumer_pocita_jen_ze_schvalenych(js):
    # schválené: 5, 4, 5 -> 4.666… -> 4.7
    assert js("out(m.prumer(A.r));", r=sada()) == 4.7


def test_prumer_zaokrouhluje_na_desetinu(js):
    recenze = [
        {"hodnoceni": 3, "stav": "schvalena"},
        {"hodnoceni": 3, "stav": "schvalena"},
        {"hodnoceni": 3, "stav": "schvalena"},
        {"hodnoceni": 4, "stav": "schvalena"},
    ]
    assert js("out(m.prumer(A.r));", r=recenze) == 3.3


def test_prumer_bez_schvalenych_je_nula(js):
    recenze = [{"hodnoceni": 5, "stav": "nova"}, {"hodnoceni": 1, "stav": "skryta"}]
    assert js("out(m.prumer(A.r));", r=recenze) == 0


def test_prumer_prazdneho_pole_je_nula(js):
    assert js("out(m.prumer([]));") == 0


def test_prumer_nepole_je_nula(js):
    assert js("out(m.prumer(null));") == 0


# ------------------------------------------------------------------- pocty

def test_pocty_podle_stavu(js):
    p = js("out(m.pocty(A.r));", r=sada())
    assert p["celkem"] == 5
    assert p["nove"] == 1
    assert p["schvalene"] == 3
    assert p["skryte"] == 1


def test_hvezdy_jsou_jen_ze_schvalenych(js):
    p = js("out(m.pocty(A.r));", r=sada())
    assert p["hvezdy"] == {"1": 0, "2": 0, "3": 0, "4": 1, "5": 2}


def test_hvezdy_maji_vzdycky_pet_klicu(js):
    p = js("out(m.pocty([]));")
    assert p["hvezdy"] == {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0}


def test_pocty_nepole(js):
    p = js("out(m.pocty(undefined));")
    assert p["celkem"] == 0 and p["nove"] == 0 and p["schvalene"] == 0 and p["skryte"] == 0


def test_neznamy_stav_se_pocita_jen_do_celkem(js):
    recenze = [{"hodnoceni": 5, "stav": "neco"}, {"hodnoceni": 5, "stav": "schvalena"}]
    p = js("out(m.pocty(A.r));", r=recenze)
    assert p["celkem"] == 2 and p["schvalene"] == 1 and p["nove"] == 0 and p["skryte"] == 0


# ------------------------------------------------------------------- naWeb

def test_na_web_jdou_jen_schvalene(js):
    ids = js("out(m.naWeb(A.r, {}).map((x) => x.id));", r=sada())
    assert ids == ["R-2", "R-4", "R-1"]


def test_na_webu_je_nejnovejsi_prvni(js):
    data = js("out(m.naWeb(A.r, {}).map((x) => x.datum));", r=sada())
    assert data == sorted(data, reverse=True)


def test_stejne_datum_si_drzi_poradi_vstupu(js):
    # R-2 i R-4 jsou z 2026-11-05 a R-2 je ve vstupu dřív
    ids = js("out(m.naWeb(A.r, {}).map((x) => x.id));", r=sada())
    assert ids.index("R-2") < ids.index("R-4")


def test_recenze_bez_data_jde_na_konec(js):
    recenze = [
        {"id": "A", "datum": "", "stav": "schvalena"},
        {"id": "B", "datum": "2026-01-01", "stav": "schvalena"},
    ]
    ids = js("out(m.naWeb(A.r, {}).map((x) => x.id));", r=recenze)
    assert ids == ["B", "A"]


def test_limit_zkrati_seznam(js):
    ids = js("out(m.naWeb(A.r, {limit: 2}).map((x) => x.id));", r=sada())
    assert ids == ["R-2", "R-4"]


def test_limit_nula_znamena_vsechny(js):
    ids = js("out(m.naWeb(A.r, {limit: 0}).map((x) => x.id));", r=sada())
    assert len(ids) == 3


def test_na_web_nemeni_vstupni_pole(js):
    stejne = js(
        "const r = A.r; m.naWeb(r, {}); out(r.map((x) => x.id).join(','));", r=sada()
    )
    assert stejne == "R-1,R-2,R-3,R-4,R-5"


def test_na_web_vraci_puvodni_objekty(js):
    stejny = js("const r = A.r; out(m.naWeb(r, {})[0] === r[1]);", r=sada())
    assert stejny is True


# ---------------------------------------------------------------- zmenStav

def test_zmen_stav_schvali_recenzi(js):
    stav = js("out(m.zmenStav(A.r, 'R-3', 'schvalena').find((x) => x.id === 'R-3').stav);", r=sada())
    assert stav == "schvalena"


def test_zmen_stav_nemeni_vstup(js):
    stav = js("const r = A.r; m.zmenStav(r, 'R-3', 'skryta'); out(r[2].stav);", r=sada())
    assert stav == "nova"


def test_zmenena_recenze_je_novy_objekt(js):
    jiny = js("const r = A.r; out(m.zmenStav(r, 'R-3', 'skryta')[2] !== r[2]);", r=sada())
    assert jiny is True


def test_ostatni_recenze_zustavaji_puvodni_objekty(js):
    stejny = js("const r = A.r; out(m.zmenStav(r, 'R-3', 'skryta')[0] === r[0]);", r=sada())
    assert stejny is True


def test_neznamy_stav_vyhodi_chybu(js):
    zprava = js(
        "try { m.zmenStav(A.r, 'R-1', 'smazana'); out(''); }"
        " catch (e) { out(String(e.message)); }",
        r=sada(),
    )
    assert "stav" in zprava.lower()


def test_neznamy_id_nic_nezmeni(js):
    ids = js("out(m.zmenStav(A.r, 'R-999', 'skryta').map((x) => x.id + ':' + x.stav));", r=sada())
    assert ids == ["R-1:schvalena", "R-2:schvalena", "R-3:nova", "R-4:schvalena", "R-5:skryta"]


def test_zmen_stav_vraci_nove_pole(js):
    jine = js("const r = A.r; out(m.zmenStav(r, 'R-999', 'skryta') !== r);", r=sada())
    assert jine is True


# ------------------------------------------------------------------ filtruj

def test_filtr_najde_jmeno_bez_diakritiky(js):
    ids = js("out(m.filtruj(A.r, 'novakova').map((x) => x.id));", r=sada())
    assert ids == ["R-1"]


def test_filtr_nehledi_na_velikost_pismen(js):
    ids = js("out(m.filtruj(A.r, 'PLZEN').map((x) => x.id));", r=sada())
    assert ids == ["R-1", "R-3"]


def test_filtr_hleda_i_v_textu(js):
    ids = js("out(m.filtruj(A.r, 'pergola').map((x) => x.id));", r=sada())
    assert ids == ["R-4"]


def test_prazdny_dotaz_vrati_vsechno(js):
    ids = js("out(m.filtruj(A.r, '').map((x) => x.id));", r=sada())
    assert len(ids) == 5


def test_chybejici_dotaz_vrati_vsechno(js):
    ids = js("out(m.filtruj(A.r).map((x) => x.id));", r=sada())
    assert len(ids) == 5


def test_filtr_nic_nenajde(js):
    ids = js("out(m.filtruj(A.r, 'traktor').map((x) => x.id));", r=sada())
    assert ids == []


def test_filtr_nemeni_poradi(js):
    ids = js("out(m.filtruj(A.r, 'a').map((x) => x.id));", r=sada())
    assert ids == sorted(ids)


def test_filtr_vraci_nove_pole(js):
    jine = js("const r = A.r; out(m.filtruj(r, '') !== r);", r=sada())
    assert jine is True


# --------------------------------------------------------- modul je čistý

def test_modul_nesaha_na_okoli():
    from pathlib import Path

    zdroj = Path(__file__).resolve().parents[1] / "src" / "lib" / "recenze.mjs"
    text = zdroj.read_text(encoding="utf8")
    for zakazane in ("require(", "import ", "document", "window", "fetch(", "new Date("):
        assert zakazane not in text, f"recenze.mjs používá {zakazane}"
