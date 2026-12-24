"""Descoberta e download dos arquivos do levantamento de preços da ANP."""

from __future__ import annotations

import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

PAGE_URL = (
    "https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/"
    "levantamento-de-precos-de-combustiveis-ultimas-semanas-pesquisadas"
)
USER_AGENT = "combustivel-ro/0.1 (+https://github.com/gabcrrstt/combustivel-ro)"
DELAY = 0.7  # segundos entre downloads

_HREF = re.compile(r'href="([^"]*arquivos-lpc/[^"]+\.xlsx)"', re.I)


def list_files(html: str, base: str = PAGE_URL) -> dict[str, list[str]]:
    """URLs dos arquivos 'resumo' e 'revendas', na ordem da página (mais novo primeiro)."""
    out: dict[str, list[str]] = {"resumo": [], "revendas": []}
    for href in _HREF.findall(html):
        url = urljoin(base, href)
        name = url.rsplit("/", 1)[-1].lower()
        kind = "resumo" if name.startswith("resumo") else "revendas" if name.startswith("revendas") else None
        if kind and url not in out[kind]:
            out[kind].append(url)
    return out


def _session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    return s


def fetch_page() -> str:
    r = _session().get(PAGE_URL, timeout=60)
    r.raise_for_status()
    return r.text


def download(url: str, cache_dir: Path, delay: float = DELAY) -> Path:
    """Baixa para o cache (não baixa de novo se já existir)."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    dest = cache_dir / url.rsplit("/", 1)[-1]
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    time.sleep(delay)
    r = _session().get(url, timeout=120)
    r.raise_for_status()
    dest.write_bytes(r.content)
    return dest
