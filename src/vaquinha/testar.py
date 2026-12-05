"""Teste de leitura de links: mostra o que o bot enxerga, sem publicar nada."""
import sys
import time

import requests

from . import produto


def testar(url: str):
    for nome_ua, ua in (("celular", produto.UA),):
        print(f"\n=== {url}  [{nome_ua}]")
        try:
            r = requests.get(url, headers={"User-Agent": ua, "Accept-Language": "pt-BR"},
                             timeout=20, allow_redirects=True)
        except Exception as e:  # noqa: BLE001
            print(f"FALHOU ao abrir: {type(e).__name__}: {e}")
            continue
        corpo = r.text.lower()
        print(f"status HTTP: {r.status_code} | tamanho: {len(r.text)} bytes")
        if any(x in corpo for x in ("captcha", "robot check", "api-services-support@amazon")):
            print("BLOQUEIO: a loja devolveu página de verificação (captcha/robô).")
        sopa = produto.BeautifulSoup(r.text, "html.parser")
        print("  <title>:", (sopa.title.get_text(strip=True)[:70] if sopa.title else "nenhum"))
        for sel in ("#productTitle", "#title", "h1", "#landingImage", "#main-image", "img.a-dynamic-image"):
            print(f"  seletor {sel}: {'achou' if sopa.select_one(sel) else 'não'}")
        for sel in (".priceToPay .a-offscreen", ".priceToPay .a-price-whole", ".a-price .a-offscreen"):
            print(f"  textos de {sel}:", [t.get_text(' ', strip=True)[:25] for t in sopa.select(sel)[:4]])
        p = produto.extrair(r.text, r.url) if r.status_code == 200 else None
        if not p:
            print("RESULTADO: não consegui ler nome e foto.")
            continue
        print(f"RESULTADO: nome={p.nome[:70]!r}")
        print(f"           foto={'sim' if p.foto else 'não'} | preço={p.preco if p.preco is not None else 'NÃO ENCONTRADO'}"
              f" | preço antigo={p.preco_antigo}")


def conferir(url: str) -> str:
    """Uma linha por link: 'OK | preço | nome' ou o motivo da falha."""
    try:
        p = produto.buscar(url)
    except Exception as e:  # noqa: BLE001
        return f"ERRO ({type(e).__name__})"
    if not p:
        return "NÃO LEU"
    from . import filtro
    ok, motivo = filtro.aprova(p)
    preco = f"R$ {p.preco:.2f}" if p.preco is not None else "SEM PREÇO"
    antigo = f" (antes {p.preco_antigo:.2f})" if p.preco_antigo else ""
    nota = f" nota={p.nota}" if p.nota is not None else " nota=?"
    try:
        h = requests.head(p.foto, timeout=15, allow_redirects=True)
        img = f"{h.status_code}, {int(h.headers.get('content-length', 0)) // 1024} KB, {h.headers.get('content-type', '?')}"
    except Exception as e:  # noqa: BLE001
        img = f"erro {type(e).__name__}"
    from . import gancho as g
    desc = round((1 - p.preco / p.preco_antigo) * 100) if p.preco and p.preco_antigo else None
    frase, origem = g.gerar(p.nome, None, "Amazon", desc)
    return f"{'APROVA ' if ok else 'REPROVA'} GANCHO[{origem}]: {frase} {motivo} | {preco}{antigo}{nota} | {p.nome[:45]} | IMG {img} | FOTO {p.foto}"


def conferir_listas():
    from . import listas
    for nicho in listas.NICHOS:
        for url in listas.ler(nicho):
            r = conferir(url)
            if "NÃO LEU" in r:
                time.sleep(12)
                r = conferir(url)
            print(f"[{nicho}] {url.rsplit('/', 1)[-1]} -> {r}", flush=True)
            time.sleep(6)


if __name__ == "__main__":
    if sys.argv[1:] == ["listas"]:
        conferir_listas()
    else:
        for u in sys.argv[1:]:
            print(f"[link] {u.rsplit('/', 1)[-1]} -> {conferir(u)}", flush=True)
            time.sleep(2)
