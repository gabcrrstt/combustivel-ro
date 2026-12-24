"""Normalização de nomes de produtos e textos da ANP."""

import unicodedata

# chave interna -> rótulo exibido no site
PRODUCTS = {
    "gasolina_comum": "Gasolina comum",
    "gasolina_aditivada": "Gasolina aditivada",
    "etanol": "Etanol",
    "diesel_s10": "Diesel S10",
    "diesel": "Diesel (S500)",
    "gnv": "GNV",
    "glp": "GLP 13 kg",
}

_ALIASES = {
    "GASOLINA COMUM": "gasolina_comum",
    "GASOLINA ADITIVADA": "gasolina_aditivada",
    "ETANOL": "etanol",
    "ETANOL HIDRATADO": "etanol",
    "DIESEL S10": "diesel_s10",
    "OLEO DIESEL S10": "diesel_s10",
    "DIESEL": "diesel",
    "OLEO DIESEL": "diesel",
    "DIESEL S500": "diesel",
    "OLEO DIESEL S500": "diesel",
    "GNV": "gnv",
    "GLP": "glp",
}


def norm(text) -> str:
    """Maiúsculas, sem acentos e sem espaços repetidos."""
    if text is None:
        return ""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.upper().split())


def product_key(name) -> str | None:
    """Chave interna do produto, ou None se não for um dos combustíveis do site."""
    return _ALIASES.get(norm(name))


# nomes de cidades de RO que a ANP publica sem acento
_CITY_NAMES = {"JI-PARANA": "Ji-Paraná", "PORTO VELHO": "Porto Velho", "PIMENTA BUENO": "Pimenta Bueno"}


def title_case(text: str) -> str:
    """Nome de cidade legível (a ANP publica em maiúsculas e sem acento)."""
    n = norm(text)
    if n in _CITY_NAMES:
        return _CITY_NAMES[n]
    small = {"DE", "DA", "DO", "DAS", "DOS", "E"}
    return " ".join(w.lower() if w in small else w.capitalize() for w in n.split(" "))
