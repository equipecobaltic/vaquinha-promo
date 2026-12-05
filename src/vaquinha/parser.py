"""Extrai links de mensagens e identifica a loja."""
import re
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s<>\"']+")

LOJAS = {
    "amazon": ("amazon.com.br", "amzn.to", "a.co"),
    "shopee": ("shopee.com.br", "shp.ee", "s.shopee.com.br"),
    "mercadolivre": ("mercadolivre.com.br", "mercadolivre.com", "meli.la"),
}


def achar_links(texto: str) -> list[str]:
    """Retorna URLs únicas na ordem em que aparecem, sem pontuação final."""
    vistos, saida = set(), []
    for m in URL_RE.findall(texto or ""):
        url = m.rstrip(".,;:!?)")
        if url not in vistos:
            vistos.add(url)
            saida.append(url)
    return saida


def identificar_loja(url: str) -> str | None:
    host = (urlparse(url).hostname or "").lower()
    for loja, dominios in LOJAS.items():
        if any(host == d or host.endswith("." + d) for d in dominios):
            return loja
    return None


def extrair_preco_do_texto(texto: str) -> float | None:
    """Pega o primeiro 'R$ 1.234,56' de um texto e devolve como número."""
    m = re.search(r"R\$\s*([\d.]+(?:,\d{1,2})?)", texto or "")
    if not m:
        return None
    return float(m.group(1).replace(".", "").replace(",", "."))
