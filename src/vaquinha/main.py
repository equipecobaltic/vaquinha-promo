"""Um ciclo do bot: lê mensagens, enche a fila, publica o que for devido."""
import os
from datetime import datetime
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from . import afiliado, agenda, config, formato, gancho, produto, shopee, telegram
from .estado import Estado
from .parser import achar_links, identificar_loja, ler_legenda, limpar_url, nome_pelo_link

FUSO = ZoneInfo("America/Sao_Paulo")
NOMES_LOJA = {"amazon": "Amazon", "mercadolivre": "Mercado Livre", "shopee": "Shopee"}
SECO = os.environ.get("DRY_RUN") == "1"   # não envia nada ao Telegram
FORCAR = os.environ.get("FORCAR") == "1"  # teste: ignora horário e limite diário


def chave_de(url: str) -> str:
    p = urlparse(url)
    return f"{(p.hostname or '').lower()}{p.path.rstrip('/')}"


def ler_mensagens(est: Estado):
    for upd in telegram.novas_mensagens(est.offset):
        est.offset = upd["update_id"] + 1
        msg = upd.get("message") or {}
        chat = msg.get("chat", {}).get("id")
        if str(chat) != config.DONO_ID:
            continue  # ignora estranhos
        fotos = msg.get("photo")
        if fotos:
            _foto_manual(est, chat, fotos[-1]["file_id"], msg.get("caption", ""))
            continue
        for url in achar_links(msg.get("text", "") + " " + msg.get("caption", "")):
            loja = identificar_loja(url)
            if not loja:
                telegram.responder(chat, f"Não conheço essa loja: {url}")
            elif est.enfileirar({"chave": chave_de(url), "url": url, "loja": loja}):
                telegram.responder(chat, f"Na fila ({len(est.dados['fila'])}) 🐮")
            else:
                telegram.responder(chat, "Esse já passou por aqui.")


def _foto_manual(est: Estado, chat, file_id: str, legenda: str):
    """Foto + legenda (preço e link) mandadas pelo dono: dispensa ler a loja."""
    dados = ler_legenda(legenda)
    if not dados["links"] or dados["preco"] is None:
        telegram.responder(chat, "Mande a foto com o preço e o link na legenda. "
                                 "Ex.: R$ 417,57 https://www.amazon.com.br/...")
        return
    url = dados["links"][0]
    loja = identificar_loja(url)
    if not loja:
        telegram.responder(chat, f"Não conheço essa loja: {url}")
        return
    limpo = limpar_url(url)
    item = {"chave": chave_de(limpo), "nome": dados["nome"] or nome_pelo_link(limpo),
            "foto": file_id, "preco": dados["preco"], "preco_antigo": dados["preco_antigo"],
            "link": afiliado.aplicar(loja, limpo), "loja": NOMES_LOJA.get(loja, ""),
            "gancho": dados["gancho"]}
    if est.enfileirar(item):
        telegram.responder(chat, f"Na fila ({len(est.dados['fila'])}) 🐮")
    else:
        telegram.responder(chat, "Esse já passou por aqui.")


def reabastecer_shopee(est: Estado, minimo: int = 6, quanto: int = 10):
    if len(est.dados["fila"]) >= minimo:
        return
    adicionados = 0
    for o in shopee.ofertas():
        if adicionados >= quanto:
            break
        adicionados += est.enfileirar(o)


def montar_item(item: dict) -> tuple[str, str | None, str] | None:
    """Devolve (legenda, foto, chave) ou None se não deu para ler o produto."""
    if "nome" in item:  # já veio pronto (Shopee)
        nome, foto, preco, antigo = item["nome"], item["foto"], item["preco"], item["preco_antigo"]
        link, loja = item["link"], item["loja"]
    else:
        p = produto.buscar(item["url"])
        if not p:
            return None
        nome, foto, preco, antigo = p.nome, p.foto, p.preco, p.preco_antigo
        link = afiliado.aplicar(item["loja"], p.url_final or item["url"])
        loja = NOMES_LOJA.get(item["loja"], "")
    legenda = formato.montar_legenda(nome, preco, antigo, link,
                                     item.get("gancho") or gancho.gerar(nome), loja)
    return legenda, foto, item["chave"]


def ciclo(agora: datetime | None = None):
    agora = agora or datetime.now(FUSO)
    est = Estado(config.ARQUIVO_ESTADO)
    est.virar_dia(agora.date())
    if not SECO:
        ler_mensagens(est)
    reabastecer_shopee(est)

    n = (min(1, len(est.dados["fila"])) if FORCAR else
         agenda.posts_neste_ciclo(agora, est.postados_hoje, len(est.dados["fila"]), config.LIMITE_DIA))
    for _ in range(n):
        item = est.proximo()
        if not item:
            break
        try:
            pronto = montar_item(item)
        except Exception as e:  # noqa: BLE001
            print(f"[erro] {item.get('url') or item['chave']}: {e}")
            pronto = None
        if not pronto:
            if not SECO and config.DONO_ID:
                telegram.responder(config.DONO_ID,
                                   f"Não consegui ler esse produto: {item.get('url', item['chave'])}")
            continue
        legenda, foto, chave = pronto
        if SECO:
            print(legenda, "\n---")
        else:
            try:
                telegram.publicar(legenda, foto)
            except RuntimeError as e:
                print(f"[erro] não consegui publicar, volta pra fila: {e}")
                est.dados["fila"].insert(0, item)
                break
        est.registrar_post(chave)
    est.salvar()
    print(f"[ciclo] hoje={est.postados_hoje} fila={len(est.dados['fila'])}")


if __name__ == "__main__":
    ciclo()
