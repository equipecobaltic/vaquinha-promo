"""Transforma um link comum em link de afiliado (Amazon e Mercado Livre)."""
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from . import config


def _com_params(url: str, extras: dict, limpar: tuple = ()) -> str:
    p = urlparse(url)
    q = [(k, v) for k, v in parse_qsl(p.query) if k not in limpar and k not in extras]
    q += list(extras.items())
    return urlunparse(p._replace(query=urlencode(q)))


def amazon(url: str) -> str:
    if not config.AMAZON_TAG:
        return url
    return _com_params(url, {"tag": config.AMAZON_TAG},
                       limpar=("ref", "ref_", "pf_rd_p", "pf_rd_r", "th", "psc"))


def mercadolivre(url: str) -> str:
    if not (config.ML_TOOL and config.ML_WORD):
        return url
    return _com_params(url, {"matt_tool": config.ML_TOOL, "matt_word": config.ML_WORD})


def aplicar(loja: str, url: str) -> str:
    if loja == "amazon":
        return amazon(url)
    if loja == "mercadolivre":
        return mercadolivre(url)
    return url  # Shopee já vem com link curto da API
