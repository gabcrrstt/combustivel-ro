import json
import shutil

from combustivel_ro import anp, cli

RES = "https://x/arquivos-lpc/2026/resumo_semanal_lpc_2026-12-13_2026-12-19.xlsx"
PREV = "https://x/arquivos-lpc/2026/resumo_semanal_lpc_2026-12-06_2026-12-12.xlsx"
REV = "https://x/arquivos-lpc/2026/revendas_lpc_2026-12-13_2026-12-19.xlsx"
FILES = {
    RES: "resumo_2026-12-13_2026-12-19.xlsx",
    PREV: "resumo_2026-12-06_2026-12-12.xlsx",
    REV: "revendas_2026-12-13_2026-12-19.xlsx",
}


def fake_anp(monkeypatch, fix, listing=None):
    monkeypatch.setattr(anp, "fetch_page", lambda: "")
    monkeypatch.setattr(anp, "list_files", lambda html: listing or {"resumo": [RES, PREV], "revendas": [REV]})

    def dl(url, cache_dir, delay=0):
        dest = cache_dir / FILES[url]
        cache_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(fix / FILES[url], dest)
        return dest

    monkeypatch.setattr(anp, "download", dl)


def test_update_commits_only_on_new_week(tmp_path, fix, monkeypatch):
    fake_anp(monkeypatch, fix)
    data, cache = tmp_path / "data", tmp_path / "cache"
    assert cli.update(data, cache) is True
    hist = json.loads((data / "history.json").read_text())
    assert [w["end"] for w in hist["weeks"]] == ["2026-12-12", "2026-12-19"]
    latest = json.loads((data / "latest.json").read_text())
    assert latest["week"]["end"] == "2026-12-19"
    assert latest["sources"]["resumo"] == RES
    before = {p.name: p.read_bytes() for p in data.iterdir()}
    # segunda execução, nada novo: nenhum arquivo muda
    assert cli.update(data, cache) is False
    assert {p.name: p.read_bytes() for p in data.iterdir()} == before


def test_update_keeps_data_when_source_down(tmp_path, fix, monkeypatch):
    fake_anp(monkeypatch, fix)
    data, cache = tmp_path / "data", tmp_path / "cache"
    cli.update(data, cache)
    before = (data / "latest.json").read_bytes()

    def boom():
        raise OSError("fora do ar")

    monkeypatch.setattr(anp, "fetch_page", boom)
    assert cli.update(data, cache) is False
    assert (data / "latest.json").read_bytes() == before


def test_update_skips_unreadable_file_once(tmp_path, fix, monkeypatch):
    fake_anp(monkeypatch, fix)
    bad = "https://x/arquivos-lpc/2026/resumo_ruim.xlsx"
    FILES[bad] = "revendas_2026-12-13_2026-12-19.xlsx"  # layout errado de propósito
    monkeypatch.setattr(anp, "list_files", lambda html: {"resumo": [RES, bad], "revendas": [REV]})
    data, cache = tmp_path / "data", tmp_path / "cache"
    assert cli.update(data, cache) is True
    hist = json.loads((data / "history.json").read_text())
    assert bad in hist["skipped"] and len(hist["weeks"]) == 1
    FILES.pop(bad)
