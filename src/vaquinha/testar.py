"""Teste de leitura de links: mostra o que o bot enxerga, sem publicar nada."""
import sys

import requests

from . import produto


def testar(url: str):
    print(f"\n=== {url}")
    try:
        r = requests.get(url, headers={"User-Agent": produto.UA, "Accept-Language": "pt-BR"},
                         timeout=20, allow_redirects=True)
    except Exception as e:  # noqa: BLE001
        print(f"FALHOU ao abrir: {type(e).__name__}: {e}")
        return
    corpo = r.text.lower()
    print(f"status HTTP: {r.status_code} | tamanho: {len(r.text)} bytes | final: {r.url[:90]}")
    if any(x in corpo for x in ("captcha", "robot check", "api-services-support@amazon")):
        print("BLOQUEIO: a loja devolveu página de verificação (captcha/robô).")
    for sel in ("#productTitle", "#landingImage", ".priceToPay .a-offscreen", ".a-price .a-offscreen",
                ".basisPrice .a-offscreen", ".a-text-price .a-offscreen", 'meta[property="og:title"]'):
        achou = produto.BeautifulSoup(r.text, "html.parser").select_one(sel)
        print(f"  seletor {sel}: {'achou' if achou else 'não'}")
    p = produto.extrair(r.text, r.url) if r.status_code == 200 else None
    if not p:
        print("RESULTADO: não consegui ler nome e foto.")
        return
    print(f"RESULTADO: nome={p.nome[:80]!r}")
    print(f"           foto={'sim' if p.foto else 'não'} | preço={p.preco if p.preco is not None else 'NÃO ENCONTRADO'}"
          f" | preço antigo={p.preco_antigo}")


if __name__ == "__main__":
    for u in sys.argv[1:]:
        testar(u)
