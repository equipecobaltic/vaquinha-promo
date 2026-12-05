"""Lê foto, nome e preço de uma página de produto (og:tags + JSON-LD)."""
import json
import re
from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup

from .parser import extrair_preco_do_texto

UA = ("Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Mobile Safari/537.36")


@dataclass
class Produto:
    nome: str
    foto: str
    preco: float | None
    preco_antigo: float | None
    url_final: str


def _jsonld(soup) -> list[dict]:
    achados = []
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            dado = json.loads(tag.string or "")
        except ValueError:
            continue
        for d in (dado if isinstance(dado, list) else [dado]):
            if isinstance(d, dict) and d.get("@type") == "Product":
                achados.append(d)
    return achados


def _num(v) -> float | None:
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


UA_PC = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
         "Chrome/124.0 Safari/537.36")
_IMG_I = re.compile(r"https://m\.media-amazon\.com/images/I/[\w%+.-]+\.(?:jpg|png|webp)")


def _preco_texto(tag) -> float | None:
    return extrair_preco_do_texto(tag.get_text(" ", strip=True)) if tag else None


def _num_br(txt: str) -> float | None:
    try:
        return float(txt.replace(".", "").replace(",", "."))
    except ValueError:
        return None


def _primeiro_preco(soup, seletores) -> float | None:
    for sel in seletores:
        for tag in soup.select(sel):
            v = _preco_texto(tag)
            if v is not None:
                return v
    return None


def _amazon(soup) -> tuple[str, str, float | None, float | None]:
    """Nome, foto, preço e preço antigo de uma página de produto da Amazon."""
    t = soup.select_one("#productTitle") or soup.select_one("#title") or soup.select_one("h1")
    nome = t.get_text(" ", strip=True) if t else ""
    if not nome and soup.title:
        nome = re.sub(r"^Amazon\.com\.br\s*:\s*", "", soup.title.get_text(strip=True))
    img = (soup.select_one("#landingImage") or soup.select_one("#imgBlkFront")
           or soup.select_one("#main-image") or soup.select_one("#imgTagWrapperId img")
           or soup.select_one("img.a-dynamic-image"))
    foto = ""
    if img:
        foto = img.get("data-old-hires") or ""
        if not foto and img.get("data-a-dynamic-image"):
            try:
                foto = next(iter(json.loads(img["data-a-dynamic-image"])), "")
            except ValueError:
                foto = ""
        foto = foto or img.get("src", "")
    if not foto:  # última chance: a 1ª imagem grande do produto embutida na página
        m = re.search(r'"hiRes"\s*:\s*"(https://[^"]+)"', str(soup)) or _IMG_I.search(str(soup))
        foto = (m.group(1) if m and m.groups() else m.group(0)) if m else ""
    preco = _primeiro_preco(soup, (
        "#corePriceDisplay_desktop_feature_div .priceToPay .a-offscreen", ".priceToPay .a-offscreen",
        "#corePrice_feature_div .a-price .a-offscreen", "#apex_desktop .a-price .a-offscreen",
        ".a-price:not(.a-text-price) .a-offscreen"))
    if preco is None:  # monta pelo "2.198" + "70" quando o texto escondido vem vazio
        inteiro = soup.select_one(".priceToPay .a-price-whole") or soup.select_one(
            ".a-price:not(.a-text-price) .a-price-whole")
        if inteiro:
            frac = inteiro.parent.select_one(".a-price-fraction")
            txt = re.sub(r"[^\d.,]", "", inteiro.get_text()).rstrip(",.")
            preco = _num_br(f"{txt},{frac.get_text(strip=True) if frac else '00'}")
    velho = _primeiro_preco(soup, (".basisPrice .a-offscreen",
                                   ".a-price.a-text-price[data-a-strike] .a-offscreen",
                                   ".a-text-price .a-offscreen"))
    if preco is not None and velho is not None and velho <= preco:
        velho = None
    return nome, foto, preco, velho


def extrair(html: str, url_final: str = "") -> Produto | None:
    soup = BeautifulSoup(html, "html.parser")
    if "amazon." in url_final:
        nome, foto, preco, velho = _amazon(soup)
        if nome and foto:
            return Produto(nome=nome, foto=foto, preco=preco, preco_antigo=velho, url_final=url_final)

    def og(nome):
        t = soup.find("meta", property=nome) or soup.find("meta", attrs={"name": nome})
        return (t.get("content") or "").strip() if t else ""

    nome, foto, preco = og("og:title"), og("og:image"), None
    for p in _jsonld(soup):
        nome = nome or p.get("name", "")
        img = p.get("image")
        foto = foto or (img[0] if isinstance(img, list) and img else img or "")
        ofertas = p.get("offers")
        ofertas = ofertas[0] if isinstance(ofertas, list) and ofertas else ofertas
        if isinstance(ofertas, dict):
            preco = _num(ofertas.get("price") or ofertas.get("lowPrice"))
    preco = preco or _num(og("product:price:amount")) or _num(og("og:price:amount"))
    if preco is None:
        preco = extrair_preco_do_texto(og("og:description"))
    if not nome or not foto:
        return None
    return Produto(nome=nome, foto=foto, preco=preco, preco_antigo=None, url_final=url_final)


def buscar(url: str, timeout: int = 20) -> Produto | None:
    """Lê como celular (a Amazon bloqueia a versão de computador com captcha)."""
    for ua in (UA,):
        r = requests.get(url, headers={"User-Agent": ua, "Accept-Language": "pt-BR"},
                         timeout=timeout, allow_redirects=True)
        if r.status_code == 200:
            p = extrair(r.text, r.url)
            if p:
                return p
    return None
