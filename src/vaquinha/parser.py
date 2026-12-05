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


_AMAZON_DP = re.compile(r"^(https?://[^/]+)/(?:[^/]+/)?(?:dp|gp/product)/([A-Z0-9]{10})", re.I)
_MARCAS = ("🐮", "🛒", "💰", "👉", "link de afiliado")


def limpar_url(url: str) -> str:
    """Tira rastreadores (?crid=..., ref=...) do link. Amazon fica em .../dp/ASIN."""
    m = _AMAZON_DP.match(url)
    if m:
        return f"{m.group(1)}/dp/{m.group(2).upper()}"  # o nome no endereço é dispensável
    p = urlparse(url)
    return f"{p.scheme}://{p.netloc}{p.path}"


def nome_pelo_link(url: str) -> str:
    """'.../Grand-Theft-Auto-VI-PlayStation/dp/B0..' -> 'Grand Theft Auto VI PlayStation'."""
    partes = [x for x in urlparse(url).path.split("/") if x]
    for i, x in enumerate(partes):
        if x == "dp" and i > 0:
            return partes[i - 1].replace("-", " ")
    return partes[0].replace("-", " ") if partes else "Produto"


def ler_legenda(texto: str) -> dict:
    """Entende uma legenda de foto: link, preço, nome e gancho opcionais."""
    links = achar_links(texto)
    gancho, nome = "", ""
    for linha in (texto or "").splitlines():
        l = linha.strip()
        if not l or URL_RE.search(l):
            continue
        if l.startswith("🐮"):
            gancho = l.lstrip("🐮").strip()
        elif any(m in l.lower() for m in _MARCAS) or extrair_preco_do_texto(l) is not None:
            continue
        elif not nome:
            nome = l
    preco = extrair_preco_do_texto(texto)
    antigo = None
    m = re.search(r"(?:\bde|antes|era)\s*:?\s*R\$\s*([\d.]+(?:,\d{1,2})?)", texto or "", re.I)
    if m:
        valor = float(m.group(1).replace(".", "").replace(",", "."))
        if preco is not None and valor > preco:
            antigo = valor
    return {"links": links, "preco": preco, "preco_antigo": antigo, "nome": nome, "gancho": gancho}


def chave_de(url: str) -> str:
    """Identificador estável de um produto: domínio + caminho (sem rastreadores)."""
    p = urlparse(limpar_url(url))
    return f"{(p.hostname or '').lower()}{p.path.rstrip('/')}"
