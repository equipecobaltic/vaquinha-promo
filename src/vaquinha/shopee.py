"""API de Afiliados da Shopee (GraphQL). Assinatura SHA256 oficial.

ATENÇÃO: campos escritos conforme a documentação pública; confirme com suas
chaves reais (veja docs/guia-passo-a-passo.md) rodando `python -m vaquinha.shopee`.
"""
import hashlib
import json
import time

import requests

from . import config

ENDPOINT = "https://open-api.affiliate.shopee.com.br/graphql"

CONSULTA = """
query ($limit: Int!, $page: Int!) {
  productOfferV2(sortType: 2, limit: $limit, page: $page, listType: 0) {
    nodes { itemId shopId productName imageUrl priceMin priceMax
            priceDiscountRate ratingStar sales offerLink productLink }
  }
}"""


def _post(query: str, variaveis: dict | None = None) -> dict:
    corpo = json.dumps({"query": query, "variables": variaveis or {}}, separators=(",", ":"))
    ts = str(int(time.time()))
    assinatura = hashlib.sha256(
        f"{config.SHOPEE_APP_ID}{ts}{corpo}{config.SHOPEE_SECRET}".encode()).hexdigest()
    r = requests.post(
        ENDPOINT, data=corpo, timeout=30,
        headers={"Content-Type": "application/json",
                 "Authorization": f"SHA256 Credential={config.SHOPEE_APP_ID}, "
                                  f"Timestamp={ts}, Signature={assinatura}"})
    r.raise_for_status()
    dado = r.json()
    if dado.get("errors"):
        raise RuntimeError(f"Shopee API: {dado['errors']}")
    return dado["data"]


def ofertas(limite: int = 30, pagina: int = 1, nota_minima: float = 4.5,
            desconto_minimo: int = 20) -> list[dict]:
    """Ofertas já com link de afiliado, filtradas por nota e desconto."""
    if not (config.SHOPEE_APP_ID and config.SHOPEE_SECRET):
        return []
    nos = _post(CONSULTA, {"limit": limite, "page": pagina})["productOfferV2"]["nodes"]
    saida = []
    for n in nos:
        desconto = int(n.get("priceDiscountRate") or 0)
        if float(n.get("ratingStar") or 0) < nota_minima or desconto < desconto_minimo:
            continue
        preco = float(n["priceMin"])
        antigo = round(preco / (1 - desconto / 100), 2) if 0 < desconto < 100 else None
        saida.append({"chave": f"shopee:{n['shopId']}:{n['itemId']}",
                      "nome": n["productName"], "foto": n["imageUrl"],
                      "preco": preco, "preco_antigo": antigo,
                      "link": n["offerLink"], "loja": "Shopee"})
    return saida


if __name__ == "__main__":
    for o in ofertas(limite=5, nota_minima=0, desconto_minimo=0):
        print(o["nome"][:60], o["preco"], o["link"])
