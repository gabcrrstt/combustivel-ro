"""Leitura das planilhas da ANP (resumo semanal e revendas), só para Rondônia."""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path

import openpyxl

from .products import norm, product_key

UF = "RONDONIA"


def _iter_table(path: Path, sheet_prefix: str | None, first_header: tuple[str, ...]):
    """Devolve (cabeçalho normalizado, linhas) da primeira aba que casa com o prefixo."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = next(
            (n for n in wb.sheetnames if sheet_prefix is None or norm(n).startswith(sheet_prefix)),
            None,
        )
        if sheet is None:
            raise ValueError(f"aba {sheet_prefix!r} não encontrada em {path.name}")
        rows = wb[sheet].iter_rows(values_only=True)
        header = None
        for row in rows:
            if row and norm(row[0]) in first_header:
                header = [norm(c) for c in row]
                break
        if header is None:
            raise ValueError(f"cabeçalho não encontrado em {path.name}")
        yield header
        yield from rows
    finally:
        wb.close()


def _to_date(v) -> date | None:
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    return None


def _num(v) -> float | None:
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v.replace(",", "."))
        except ValueError:
            return None
    return None


def _col(header: list[str], *names: str) -> int:
    for n in names:
        if n in header:
            return header.index(n)
    raise ValueError(f"coluna ausente: {names} em {header}")


def parse_summary(path: Path) -> dict:
    """Resumo semanal: médias de Rondônia (estado) e dos municípios pesquisados.

    Retorna {"start": date, "end": date, "state": {produto: stats}, "cities": {cidade: {produto: stats}}}.
    """
    out: dict = {"start": None, "end": None, "state": {}, "cities": {}}

    def stats(row, h):
        return {
            "avg": _num(row[_col(h, "PRECO MEDIO REVENDA")]),
            "min": _num(row[_col(h, "PRECO MINIMO REVENDA")]),
            "max": _num(row[_col(h, "PRECO MAXIMO REVENDA")]),
            "n": int(_num(row[_col(h, "NUMERO DE POSTOS PESQUISADOS")]) or 0),
        }

    for sheet, level in (("ESTADOS", "state"), ("MUNICIPIO", "cities")):
        it = _iter_table(path, sheet, ("DATA INICIAL",))
        h = next(it)
        i_uf = _col(h, "ESTADOS", "ESTADO")
        i_prod = _col(h, "PRODUTO")
        i_city = _col(h, "MUNICIPIO") if level == "cities" else None
        for row in it:
            if not row or norm(row[i_uf]) != UF:
                continue
            key = product_key(row[i_prod])
            if key is None:
                continue
            s = stats(row, h)
            if s["avg"] is None:
                continue
            out["start"] = out["start"] or _to_date(row[0])
            out["end"] = out["end"] or _to_date(row[1])
            if level == "state":
                out["state"][key] = s
            else:
                out["cities"].setdefault(norm(row[i_city]), {})[key] = s
    if out["end"] is None:
        raise ValueError(f"sem dados de Rondônia em {path.name}")
    return out


def parse_stations(path: Path) -> dict:
    """Planilha de revendas: preço por posto em Rondônia.

    Retorna {"start": date, "end": date, "stations": [ {...} ]}, um item por posto
    (CNPJ + bandeira + endereço), com os preços de cada produto.
    """
    it = _iter_table(path, None, ("CNPJ",))
    h = next(it)
    c = {
        k: _col(h, k)
        for k in (
            "CNPJ",
            "RAZAO",
            "FANTASIA",
            "ENDERECO",
            "NUMERO",
            "COMPLEMENTO",
            "BAIRRO",
            "CEP",
            "MUNICIPIO",
            "ESTADO",
            "BANDEIRA",
            "PRODUTO",
            "PRECO DE REVENDA",
            "DATA DA COLETA",
        )
    }
    stations: dict[tuple, dict] = {}
    for row in it:
        if not row or norm(row[c["ESTADO"]]) != UF:
            continue
        key = product_key(row[c["PRODUTO"]])
        price = _num(row[c["PRECO DE REVENDA"]])
        if key is None or price is None:
            continue
        cnpj = str(row[c["CNPJ"]]).zfill(14)
        sid = (cnpj, norm(row[c["ENDERECO"]]), str(row[c["NUMERO"]]))
        st = stations.setdefault(
            sid,
            {
                "cnpj": cnpj,
                "name": (row[c["FANTASIA"]] or row[c["RAZAO"]] or "").strip(),
                "brand": (row[c["BANDEIRA"]] or "").strip(),
                "address": _address(row, c),
                "neighborhood": (row[c["BAIRRO"]] or "").strip(),
                "city": norm(row[c["MUNICIPIO"]]),
                "prices": {},
            },
        )
        d = _to_date(row[c["DATA DA COLETA"]])
        st["prices"][key] = {"price": price, "date": d.isoformat() if d else None}
    all_dates = [p["date"] for s in stations.values() for p in s["prices"].values() if p["date"]]
    if not stations:
        raise ValueError(f"sem postos de Rondônia em {path.name}")
    return {
        "stations": list(stations.values()),
        "first_collect": min(all_dates),
        "last_collect": max(all_dates),
    }


def _address(row, c) -> str:
    street = (row[c["ENDERECO"]] or "").strip()
    num = row[c["NUMERO"]]
    comp = (row[c["COMPLEMENTO"]] or "").strip() if row[c["COMPLEMENTO"]] else ""
    parts = [street]
    if num not in (None, "", "S/N"):
        parts[0] = f"{street}, {num}"
    elif num == "S/N":
        parts[0] = f"{street}, s/n"
    if comp:
        parts.append(comp)
    return " - ".join(p for p in parts if p)


def stations_period(path: Path) -> tuple[date, date]:
    """Período 'PERÍODO: dd/mm/aaaa A dd/mm/aaaa' do cabeçalho da planilha de revendas."""
    wb = openpyxl.load_workbook(path, read_only=True)
    try:
        for row in wb.worksheets[0].iter_rows(max_row=12, values_only=True):
            text = norm(row[0])
            m = re.search(r"(\d\d)/(\d\d)/(\d{4}) A (\d\d)/(\d\d)/(\d{4})", text)
            if m:
                d1, m1, y1, d2, m2, y2 = map(int, m.groups())
                return date(y1, m1, d1), date(y2, m2, d2)
    finally:
        wb.close()
    raise ValueError(f"período não encontrado em {path.name}")
