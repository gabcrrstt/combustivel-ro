"""Gera as planilhas minúsculas de teste (mesmo layout da ANP, poucas linhas)."""

from datetime import datetime
from pathlib import Path

import openpyxl

OUT = Path(__file__).parent / "fixtures"
D = datetime


def summary(path, start, end, rows):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    head = [
        "DATA INICIAL",
        "DATA FINAL",
        "ESTADO",
        "MUNICÍPIO",
        "PRODUTO",
        "NÚMERO DE POSTOS PESQUISADOS",
        "UNIDADE DE MEDIDA",
        "PREÇO MÉDIO REVENDA",
        "DESVIO PADRÃO REVENDA",
        "PREÇO MÍNIMO REVENDA",
        "PREÇO MÁXIMO REVENDA",
        "COEF DE VARIAÇÃO REVENDA",
    ]
    ws = wb.create_sheet("MUNICIPIOS")
    ws.append(["LEVANTAMENTO DE PREÇOS DE COMBUSTÍVEIS"])
    ws.append([])
    ws.append(head)
    for uf, city, prod, n, avg, mn, mx in rows:
        ws.append([start, end, uf, city, prod, n, "R$/l", avg, 0.1, mn, mx, 0.01])
    ws = wb.create_sheet("ESTADOS")
    ws.append(["LEVANTAMENTO DE PREÇOS DE COMBUSTÍVEIS"])
    ws.append([])
    ws.append(["DATA INICIAL", "DATA FINAL", "REGIAO", "ESTADOS"] + head[4:])
    for uf, prod, n, avg, mn, mx in [
        ("RONDONIA", "GASOLINA COMUM", 63, 7.40, 6.99, 8.29),
        ("RONDONIA", "ETANOL HIDRATADO", 39, 5.13, 4.87, 5.99),
        ("RONDONIA", "OLEO DIESEL", 43, 7.30, 6.71, 8.24),
        ("RONDONIA", "OLEO DIESEL S10", 52, 7.49, 6.79, 8.29),
        ("RONDONIA", "GLP", 57, 130.91, 115, 150),
        ("ACRE", "GASOLINA COMUM", 12, 7.9, 7.5, 8.5),
        ("RONDONIA", "GASOLINA ADITIVADA", 56, 7.5, 7.14, 7.98),
    ]:
        ws.append([start, end, "NORTE", uf, prod, n, "R$/l", avg, 0.1, mn, mx, 0.01])
    wb.save(path)


def stations(path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "POSTOS REVENDEDORES"
    ws.append(["AGÊNCIA NACIONAL DO PETRÓLEO, GÁS NATURAL E BIOCOMBUSTÍVEIS - ANP"])
    ws.append(["PERÍODO: 13/12/2026 A 19/12/2026"])
    ws.append([])
    ws.append(
        [
            "CNPJ",
            "RAZÃO",
            "FANTASIA",
            "ENDEREÇO",
            "NÚMERO",
            "COMPLEMENTO",
            "BAIRRO",
            "CEP",
            "MUNICÍPIO",
            "ESTADO",
            "BANDEIRA",
            "PRODUTO",
            "UNIDADE DE MEDIDA",
            "PREÇO DE REVENDA",
            "DATA DA COLETA",
        ]
    )
    rows = [
        (
            5147841000140,
            "D.E. LTDA",
            "AUTO POSTO CANAA",
            "AVENIDA CANAA",
            2987,
            None,
            "SETOR 03",
            "ARIQUEMES",
            "RONDONIA",
            "IPIRANGA",
            "GASOLINA COMUM",
            7.38,
            D(2026, 12, 15),
        ),
        (
            5147841000140,
            "D.E. LTDA",
            "AUTO POSTO CANAA",
            "AVENIDA CANAA",
            2987,
            None,
            "SETOR 03",
            "ARIQUEMES",
            "RONDONIA",
            "IPIRANGA",
            "ETANOL",
            5.26,
            D(2026, 12, 15),
        ),
        (
            1788375000120,
            "SAO VICENTE LTDA",
            None,
            "LOTE 102",
            "S/N",
            "GLEBA 05",
            "SETOR DE CHACARAS",
            "ARIQUEMES",
            "RONDONIA",
            "BRANCA",
            "DIESEL S10",
            7.65,
            D(2026, 12, 16),
        ),
        (
            1788375000120,
            "SAO VICENTE LTDA",
            None,
            "LOTE 102",
            "S/N",
            "GLEBA 05",
            "SETOR DE CHACARAS",
            "ARIQUEMES",
            "RONDONIA",
            "BRANCA",
            "GASOLINA COMUM",
            7.10,
            D(2026, 12, 16),
        ),
        (
            9999999000199,
            "POSTO DO ACRE",
            "POSTO ACRE",
            "RUA X",
            1,
            None,
            "CENTRO",
            "RIO BRANCO",
            "ACRE",
            "VIBRA",
            "GASOLINA COMUM",
            7.9,
            D(2026, 12, 15),
        ),
        (
            1234567000100,
            "POSTO LTDA",
            "POSTO SEM PRECO",
            "RUA Y",
            2,
            None,
            "CENTRO",
            "VILHENA",
            "RONDONIA",
            "VIBRA",
            "GASOLINA COMUM",
            None,
            D(2026, 12, 15),
        ),
        (
            1234567000100,
            "POSTO LTDA",
            "POSTO SEM PRECO",
            "RUA Y",
            2,
            None,
            "CENTRO",
            "VILHENA",
            "RONDONIA",
            "VIBRA",
            "QUEROSENE",
            9.0,
            D(2026, 12, 15),
        ),
    ]
    for cnpj, rz, fa, end, num, comp, bairro, mun, uf, band, prod, preco, data in rows:
        ws.append(
            [cnpj, rz, fa, end, num, comp, bairro, 76870497, mun, uf, band, prod, "R$ / litro", preco, data]
        )
    wb.save(path)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    cities = [
        ("RONDONIA", "ARIQUEMES", "GASOLINA COMUM", 16, 7.33, 7.10, 7.60),
        ("RONDONIA", "ARIQUEMES", "ETANOL HIDRATADO", 12, 5.20, 5.00, 5.40),
        ("RONDONIA", "PORTO VELHO", "GASOLINA COMUM", 39, 7.46, 6.99, 8.29),
        ("ACRE", "RIO BRANCO", "GASOLINA COMUM", 10, 7.90, 7.5, 8.5),
    ]
    summary(OUT / "resumo_2026-12-13_2026-12-19.xlsx", D(2026, 12, 13), D(2026, 12, 19), cities)
    prev = [(u, c, p, n, round(a - 0.10, 2), mn, mx) for u, c, p, n, a, mn, mx in cities]
    summary(OUT / "resumo_2026-12-06_2026-12-12.xlsx", D(2026, 12, 6), D(2026, 12, 12), prev)
    stations(OUT / "revendas_2026-12-13_2026-12-19.xlsx")
