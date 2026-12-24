from datetime import date

from combustivel_ro import parse
from combustivel_ro.products import norm, product_key, title_case


def test_product_aliases():
    assert product_key("ETANOL HIDRATADO") == "etanol"
    assert product_key("Óleo Diesel S10") == "diesel_s10"
    assert product_key("OLEO DIESEL") == "diesel"
    assert product_key("DIESEL S500") == "diesel"
    assert product_key("GLP") == "glp"
    assert product_key("QUEROSENE") is None


def test_norm_and_city_names():
    assert norm("  Rondônia ") == "RONDONIA"
    assert title_case("JI-PARANA") == "Ji-Paraná"
    assert title_case("PIMENTA BUENO") == "Pimenta Bueno"


def test_summary_keeps_only_rondonia(fix):
    s = parse.parse_summary(fix / "resumo_2026-12-13_2026-12-19.xlsx")
    assert (s["start"], s["end"]) == (date(2026, 12, 13), date(2026, 12, 19))
    assert set(s["cities"]) == {"ARIQUEMES", "PORTO VELHO"}
    assert s["state"]["gasolina_comum"] == {"avg": 7.4, "min": 6.99, "max": 8.29, "n": 63}
    assert set(s["state"]) == {
        "gasolina_comum",
        "gasolina_aditivada",
        "etanol",
        "diesel",
        "diesel_s10",
        "glp",
    }
    assert s["cities"]["ARIQUEMES"]["etanol"]["avg"] == 5.2


def test_stations_grouping_and_filters(fix):
    r = parse.parse_stations(fix / "revendas_2026-12-13_2026-12-19.xlsx")
    by_name = {s["name"]: s for s in r["stations"]}
    # posto do Acre, produto fora da lista e preço vazio ficam de fora
    assert set(by_name) == {"AUTO POSTO CANAA", "SAO VICENTE LTDA"}
    canaa = by_name["AUTO POSTO CANAA"]
    assert canaa["cnpj"] == "05147841000140"
    assert canaa["address"] == "AVENIDA CANAA, 2987"
    assert canaa["prices"]["etanol"] == {"price": 5.26, "date": "2026-12-15"}
    sv = by_name["SAO VICENTE LTDA"]  # sem nome fantasia: usa a razão social
    assert sv["address"] == "LOTE 102, s/n - GLEBA 05"
    assert (r["first_collect"], r["last_collect"]) == ("2026-12-15", "2026-12-16")


def test_stations_period(fix):
    assert parse.stations_period(fix / "revendas_2026-12-13_2026-12-19.xlsx") == (
        date(2026, 12, 13),
        date(2026, 12, 19),
    )
