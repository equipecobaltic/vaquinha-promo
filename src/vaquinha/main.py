"""Um ciclo do bot: lê mensagens, enche a fila, publica o que for devido."""
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from . import afiliado, agenda, config, filtro, formato, gancho, listas, produto, shopee, telegram
from .estado import Estado
from .parser import achar_links, chave_de, identificar_loja, ler_legenda, limpar_url, nome_pelo_link

FUSO = ZoneInfo("America/Sao_Paulo")
NOMES_LOJA = {"amazon": "Amazon", "mercadolivre": "Mercado Livre", "shopee": "Shopee"}
SECO = os.environ.get("DRY_RUN") == "1"   # não envia nada ao Telegram
FORCAR = os.environ.get("FORCAR") == "1"  # teste: ignora horário e limite diário


def ler_mensagens(est: Estado):
    for upd in telegram.novas_mensagens(est.offset):
        est.offset = upd["update_id"] + 1
        msg = upd.get("message") or {}
        chat = msg.get("chat", {}).get("id")
        if str(chat) != config.DONO_ID:
            continue  # ignora estranhos
        texto = (msg.get("text") or "").strip()
        if texto.startswith("/"):
            _comando(chat, texto)
            continue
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


def _comando(chat, texto: str):
    cmd, _, resto = texto.partition(" ")
    cmd = cmd.split("@")[0].lower()
    if cmd == "/listas":
        telegram.responder(chat, "Listas por nicho:\n" + listas.resumo())
    elif cmd == "/add":
        nome, _, links_txt = resto.strip().partition(" ")
        nicho = listas.achar_nicho(nome)
        links = achar_links(links_txt)
        if not nicho or not links:
            telegram.responder(chat, "Use: /add <nicho> <link>\nNichos: " + ", ".join(listas.NICHOS))
            return
        novos = 0
        for url in links:
            if not identificar_loja(url):
                telegram.responder(chat, f"Não conheço essa loja: {url}")
            elif listas.adicionar(nicho, url):
                novos += 1
        total = len(listas.ler(nicho))
        telegram.responder(chat, f"{novos} novo(s) em {listas.NICHOS[nicho]} ({total} no total) 🐮")
    else:
        telegram.responder(chat, "Comandos: /add <nicho> <link>  ·  /listas")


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
    item = {"chave": chave_de(limpo), "nome": dados["nome"] or nome_pelo_link(url),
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


def montar_item(item: dict, recentes: list[str] | None = None) -> tuple[str, str | None, str, float | None] | None:
    """Devolve (legenda, foto, chave) ou None se não deu para ler o produto."""
    if "nome" in item:  # já veio pronto (Shopee)
        nome, foto, preco, antigo = item["nome"], item["foto"], item["preco"], item["preco_antigo"]
        link, loja = item["link"], item["loja"]
    else:
        p = produto.buscar(item["url"])
        if not p:
            return None
        if item.get("da_lista"):
            ok, motivo = filtro.aprova(p)
            print(f"[lista] {item['url'].rsplit('/', 1)[-1]}: {'aprovado' if ok else 'reprovado'} ({motivo})")
            if not ok:
                return None
        nome, foto, preco, antigo = p.nome, p.foto, p.preco, p.preco_antigo
        link = afiliado.aplicar(item["loja"], p.url_final or item["url"])
        loja = NOMES_LOJA.get(item["loja"], "")
    desconto = round((1 - preco / antigo) * 100) if preco and antigo and antigo > preco else None
    frase = item.get("gancho")
    origem = "manual"
    if not frase:
        frase, origem = gancho.gerar(nome, item.get("nicho"), loja, desconto, recentes)
    print(f"[gancho] ({origem}) {frase}")
    legenda = formato.montar_legenda(nome, preco, antigo, link, frase, loja)
    return legenda, foto, item["chave"], preco


def gancho_usado(legenda: str) -> str:
    """Pega a frase da primeira linha da legenda ('🐮 <i>frase</i>')."""
    return legenda.splitlines()[0].replace("🐮", "").replace("<i>", "").replace("</i>", "").strip()


def ciclo(agora: datetime | None = None):
    agora = agora or datetime.now(FUSO)
    est = Estado(config.ARQUIVO_ESTADO)
    est.virar_dia(agora.date())
    if not SECO:
        ler_mensagens(est)
    reabastecer_shopee(est)

    hoje = agora.date()
    if FORCAR:
        n = 1
    else:  # conta também o que as listas podem fornecer
        n = agenda.posts_neste_ciclo(agora, est.postados_hoje, len(est.dados["fila"]) + 2, config.LIMITE_DIA)
    postados, tentativas = 0, 0
    while postados < n and tentativas < n + 4:  # item que falha não gasta a vaga do ciclo
        tentativas += 1
        if not est.dados["fila"]:  # nada seu na fila: vai para as listas
            novo = listas.proximo_item(est, hoje)
            if novo:
                est.enfileirar_lista(novo)
        item = est.proximo()
        if not item:
            break
        try:
            pronto = montar_item(item, est.dados["ganchos"])
        except Exception as e:  # noqa: BLE001
            print(f"[erro] {item.get('url') or item['chave']}: {e}")
            pronto = None
        if pronto and item.get("da_lista") and pronto[3] is None:
            print(f"[lista] sem preço, não posto: {item['url']}")
            pronto = None  # produto de lista só sai com o preço do dia
        if not pronto:
            if item.get("da_lista"):
                listas.marcar(est, item["chave"], hoje, falhou=True)
            if not SECO and not item.get("da_lista") and config.DONO_ID:
                telegram.responder(config.DONO_ID,
                                   f"Não consegui ler esse produto: {item.get('url', item['chave'])}")
            continue
        legenda, foto, chave, _preco = pronto
        if SECO:
            print(legenda, "\n---")
        else:
            try:
                telegram.publicar(legenda, foto)
            except RuntimeError as e:
                print(f"[erro] não consegui publicar, volta pra fila: {e}")
                est.dados["fila"].insert(0, item)
                break
        if item.get("da_lista"):
            listas.marcar(est, chave, hoje)
        est.registrar_post(chave)
        est.lembrar_gancho(gancho_usado(legenda))
        postados += 1
    est.salvar()
    print(f"[ciclo] hoje={est.postados_hoje} fila={len(est.dados['fila'])}")


if __name__ == "__main__":
    ciclo()
