from combustivel_ro import anp, build, parse


def test_change():
    assert build.change({"avg": 7.46}, {"avg": 7.36}) == {"delta": 0.1, "pct": 1.4}
    assert build.change({"avg": 7.0}, {"avg": 7.5}) == {"delta": -0.5, "pct": -6.7}
    assert build.change({"avg": 7.0}, None) is None
    assert build.change(None, {"avg": 7.0}) is None


def test_add_week_dedup_and_order():
    h = []
    assert build.add_week(h, {"end": "2026-12-12"})
    assert build.add_week(h, {"end": "2026-12-05"})
    assert not build.add_week(h, {"end": "2026-12-12"})
    assert [w["end"] for w in h] == ["2026-12-05", "2026-12-12"]


def test_previous_week_needs_exact_7_days():
    h = [{"end": "2026-12-05"}, {"end": "2026-12-12"}]
    assert build.previous_week(h, "2026-12-19")["end"] == "2026-12-12"
    assert build.previous_week(h, "2026-12-26") is None  # lacuna: não compara


def test_build_latest(fix):
    cur = build.week_record(parse.parse_summary(fix / "resumo_2026-12-13_2026-12-19.xlsx"))
    prev = build.week_record(parse.parse_summary(fix / "resumo_2026-12-06_2026-12-12.xlsx"))
    st = parse.parse_stations(fix / "revendas_2026-12-13_2026-12-19.xlsx")
    d = build.build_latest(cur, prev, st, {"resumo": "r", "revendas": "v"})
    assert d["week"] == {"start": "2026-12-13", "end": "2026-12-19"}
    assert list(d["products"])[0] == "gasolina_comum"
    assert "gnv" not in d["products"]  # só aparece se a ANP publicar
    assert d["cities"]["ARIQUEMES"]["name"] == "Ariquemes"
    assert len(d["cities"]["ARIQUEMES"]["stations"]) == 2
    assert d["cities"]["PORTO VELHO"]["stations"] == []
    assert d["cities"]["ARIQUEMES"]["change"]["gasolina_comum"] == {"delta": 0.1, "pct": 1.4}
    assert d["state"]["change"]["gasolina_comum"] is not None


def test_list_files_orders_and_dedups():
    base = "https://www.gov.br/x/arquivos-lpc/2026/"
    html = (
        "".join(
            f'<a href="{base}{n}">x</a>'
            for n in [
                "resumo_semanal_lpc_b.xlsx",
                "revendas_lpc_b.xlsx",
                "Resumo_SEMANAL_LPC_a.xlsx",
                "resumo_semanal_lpc_b.xlsx",
            ]
        )
        + '<a href="/outra/coisa.xlsx">y</a>'
    )
    f = anp.list_files(html)
    assert [u.rsplit("/", 1)[-1] for u in f["resumo"]] == [
        "resumo_semanal_lpc_b.xlsx",
        "Resumo_SEMANAL_LPC_a.xlsx",
    ]
    assert len(f["revendas"]) == 1
