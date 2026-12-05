from datetime import datetime

from vaquinha import afiliado, agenda, config, estado, formato, parser, produto


def test_achar_links_limpa_pontuacao_e_duplicados():
    t = "olha https://amzn.to/abc, e https://amzn.to/abc. tbm https://shp.ee/x)"
    assert parser.achar_links(t) == ["https://amzn.to/abc", "https://shp.ee/x"]


def test_identificar_loja():
    assert parser.identificar_loja("https://www.amazon.com.br/dp/B0") == "amazon"
    assert parser.identificar_loja("https://s.shopee.com.br/abc") == "shopee"
    assert parser.identificar_loja("https://produto.mercadolivre.com.br/MLB-1") == "mercadolivre"
    assert parser.identificar_loja("https://fakeamazon.com.br.evil.com/x") is None


def test_preco_do_texto():
    assert parser.extrair_preco_do_texto("por apenas R$ 1.299,90 hoje") == 1299.90
    assert parser.extrair_preco_do_texto("sem preço") is None


def test_legenda():
    l = formato.montar_legenda("Fone X", 79.9, 159.8, "https://x.co/1", "Esse eu levaria.", "Amazon")
    assert "R$ 79,90" in l and "50% off" in l and "https://x.co/1" in l
    assert l.startswith("🐮 <i>Esse eu levaria.</i>")


def test_legenda_escapa_html_e_sem_preco():
    l = formato.montar_legenda("A <b>&</b>", None, None, "https://x.co", "Oi")
    assert "&lt;b&gt;" in l and "💰" not in l


def test_afiliado_amazon(monkeypatch):
    monkeypatch.setattr(config, "AMAZON_TAG", "vaca-20")
    u = afiliado.amazon("https://www.amazon.com.br/dp/B0?ref=x&tag=outro&th=1")
    assert "tag=vaca-20" in u and "tag=outro" not in u and "ref=" not in u


def test_afiliado_sem_config_mantem_link(monkeypatch):
    monkeypatch.setattr(config, "ML_TOOL", "")
    assert afiliado.mercadolivre("https://x.com/p") == "https://x.com/p"


def test_agenda_fora_do_horario_nao_posta():
    assert agenda.posts_neste_ciclo(datetime(2026, 1, 1, 3, 0), 0, 10) == 0
    assert agenda.posts_neste_ciclo(datetime(2026, 1, 1, 22, 0), 0, 10) == 0


def test_agenda_respeita_limite_e_fila():
    assert agenda.posts_neste_ciclo(datetime(2026, 1, 1, 21, 30), 20, 10) == 0
    assert agenda.posts_neste_ciclo(datetime(2026, 1, 1, 12, 0), 0, 0) == 0


def test_agenda_fecha_20_posts_no_dia():
    total = 0
    for h in range(8, 22):
        for m in (0, 30):
            total += agenda.posts_neste_ciclo(datetime(2026, 1, 1, h, m), total, 99)
    assert total == 20


def test_estado_dedupe_e_dia(tmp_path):
    e = estado.Estado(tmp_path / "e.json")
    assert e.enfileirar({"chave": "a"}) and not e.enfileirar({"chave": "a"})
    e.registrar_post("b")
    assert not e.enfileirar({"chave": "b"})
    e.salvar()
    e2 = estado.Estado(tmp_path / "e.json")
    assert e2.postados_hoje == 1 and len(e2.dados["fila"]) == 1


def test_extrair_produto_og_e_jsonld():
    html = """<html><head><meta property="og:title" content="Panela"/>
    <meta property="og:image" content="https://i/p.jpg"/>
    <script type="application/ld+json">{"@type":"Product","offers":{"price":"89.90"}}</script>
    </head></html>"""
    p = produto.extrair(html)
    assert (p.nome, p.foto, p.preco) == ("Panela", "https://i/p.jpg", 89.90)
    assert produto.extrair("<html></html>") is None


def test_legenda_de_foto_do_dono():
    txt = ("🐮 Não deixa pra depois.\n\nGrand Theft Auto VI – PlayStation 5\n\n💰 R$ 417,57\n"
           "🛒 Amazon\n👉 https://www.amazon.com.br/Grand-Theft-Auto-VI-PlayStation/dp/B0H6KT2RWH?tag=X\n\n"
           "Link de afiliado: o preço pode mudar a qualquer hora.")
    d = parser.ler_legenda(txt)
    assert d["preco"] == 417.57 and d["gancho"] == "Não deixa pra depois."
    assert d["nome"] == "Grand Theft Auto VI – PlayStation 5" and len(d["links"]) == 1


def test_limpar_url_amazon_e_nome_pelo_link():
    u = "https://www.amazon.com.br/Grand-Theft-Auto-VI-PlayStation/dp/B0H6KT2RWH/ref=sr_1_1?crid=3J&qid=1"
    assert parser.limpar_url(u) == "https://www.amazon.com.br/dp/B0H6KT2RWH"
    assert parser.nome_pelo_link(u) == "Grand Theft Auto VI PlayStation"


def test_telegram_tenta_de_novo_quando_conexao_cai(monkeypatch):
    import requests
    from vaquinha import telegram
    chamadas = []

    class R:
        def json(self):
            return {"ok": True, "result": 1}

    def falso(*a, **k):
        chamadas.append(1)
        if len(chamadas) < 3:
            raise requests.ConnectionError("reset")
        return R()

    monkeypatch.setattr(telegram.requests, "post", falso)
    monkeypatch.setattr(telegram.time, "sleep", lambda s: None)
    assert telegram._chamar("getMe") == 1 and len(chamadas) == 3


def test_responder_nao_derruba_o_ciclo(monkeypatch):
    from vaquinha import telegram
    monkeypatch.setattr(telegram, "_chamar", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("x")))
    telegram.responder(1, "oi")  # não deve levantar erro


def test_legenda_com_preco_antigo():
    txt = ("🐮 Desconto de verdade.\n\nSamsung Galaxy A57 5G 256GB\n\n💰 R$ 2.198,70\n"
           "De R$ 3.999,00\n🛒 Amazon\n👉 https://www.amazon.com.br/x/dp/B0H6KT2RWH")
    d = parser.ler_legenda(txt)
    assert d["preco"] == 2198.70 and d["preco_antigo"] == 3999.00
    assert d["nome"] == "Samsung Galaxy A57 5G 256GB"
    assert parser.ler_legenda("R$ 50,00 https://x.co/a")["preco_antigo"] is None


def test_extrair_amazon():
    html = """<html><body><span id="productTitle"> Samsung A57 </span>
    <img id="landingImage" data-old-hires="https://m.media-amazon.com/x.jpg" src="https://m/s.jpg">
    <div class="priceToPay"><span class="a-price"><span class="a-offscreen">R$ 2.198,70</span></span></div>
    <span class="basisPrice"><span class="a-price a-text-price"><span class="a-offscreen">R$ 3.999,00</span></span></span>
    </body></html>"""
    p = produto.extrair(html, "https://www.amazon.com.br/dp/B0GVSY9479")
    assert (p.nome, p.foto, p.preco, p.preco_antigo) == (
        "Samsung A57", "https://m.media-amazon.com/x.jpg", 2198.70, 3999.00)


def test_amazon_preco_vem_do_priceToPay_e_nunca_do_total_parcelado():
    html = """<html><body><span id="title">Samsung A57</span>
    <img id="main-image" src="https://m.media-amazon.com/images/I/x.jpg">
    <div class="priceToPay"><span class="a-price"><span class="a-offscreen"></span>
      <span class="a-price-whole">2.198<span class="a-price-decimal">,</span></span><span class="a-price-fraction">70</span></span></div>
    <span class="a-price"><span class="a-offscreen">R$&nbsp;2.443,00</span></span></body></html>"""
    p = produto.extrair(html, "https://www.amazon.com.br/dp/B0GVSY9479")
    assert p.preco == 2198.70
    sem = html.replace('class="priceToPay"', 'class="outro"')
    assert produto.extrair(sem, "https://www.amazon.com.br/dp/B0GVSY9479").preco is None


def test_listas_adicionar_rodar_e_cooldown(tmp_path, monkeypatch):
    from datetime import date
    from vaquinha import listas
    monkeypatch.setattr(config, "PASTA_LISTAS", str(tmp_path))
    assert listas.achar_nicho("Celular") == "celulares" and listas.achar_nicho("maromba") == "suplementos"
    assert listas.achar_nicho("xyz") is None
    assert listas.adicionar("celulares", "https://www.amazon.com.br/a-b/dp/B000000001?ref=x")
    assert not listas.adicionar("celulares", "https://www.amazon.com.br/dp/B000000001")  # mesmo produto
    listas.adicionar("livros", "https://www.amazon.com.br/dp/B000000002")
    est = estado.Estado(tmp_path / "e.json")
    hoje = date(2026, 12, 5)
    a = listas.proximo_item(est, hoje)
    assert a["nicho"] == "celulares" and a["url"].endswith("/dp/B000000001")
    listas.marcar(est, a["chave"], hoje)
    b = listas.proximo_item(est, hoje)
    assert b["nicho"] == "livros"            # roda entre os nichos
    listas.marcar(est, b["chave"], hoje)
    assert listas.proximo_item(est, hoje) is None            # os dois estão no intervalo
    assert listas.proximo_item(est, date(2026, 12, 25))["nicho"] in ("celulares", "livros")
    listas.marcar(est, a["chave"], hoje, falhou=True)        # falha: tenta de novo no dia seguinte
    assert listas.proximo_item(est, date(2026, 12, 6)) is not None


def test_filtro_de_qualidade(monkeypatch):
    from vaquinha import filtro
    monkeypatch.setattr(config, "MIN_DESCONTO", 15)
    monkeypatch.setattr(config, "MIN_NOTA", 4.3)
    P = produto.Produto
    base = dict(foto="f", url_final="u")
    assert filtro.aprova(P(nome="A", preco=80, preco_antigo=100, nota=4.6, **base))[0]
    assert filtro.aprova(P(nome="A", preco=80, preco_antigo=100, nota=None, **base))[0]   # nota desconhecida passa
    assert not filtro.aprova(P(nome="A", preco=95, preco_antigo=100, nota=4.8, **base))[0]  # só 5%
    assert not filtro.aprova(P(nome="A", preco=80, preco_antigo=None, nota=4.8, **base))[0]  # sem preço antigo
    assert not filtro.aprova(P(nome="A", preco=80, preco_antigo=100, nota=4.0, **base))[0]  # nota baixa
    assert not filtro.aprova(P(nome="A", preco=None, preco_antigo=100, **base))[0]          # sem preço


def test_nota_e_avaliacoes():
    from bs4 import BeautifulSoup
    s = BeautifulSoup('<div id="averageCustomerReviews"><span id="acrPopover" title="4,7 de 5 estrelas"></span>'
                      '<span id="acrCustomerReviewText">(2.853)</span></div>', "html.parser")
    assert produto._nota(s) == (4.7, 2853)


def test_ampliar_foto_da_amazon():
    mini = "https://m.media-amazon.com/images/I/61n+FriejZL._AC_UF350,350_QL50_.jpg"
    assert produto.ampliar(mini) == "https://m.media-amazon.com/images/I/61n+FriejZL.jpg"
    assert produto.ampliar("https://i/1.jpg") == "https://i/1.jpg"
    assert produto.ampliar("https://m.media-amazon.com/images/I/ab.jpg") == "https://m.media-amazon.com/images/I/ab.jpg"


def test_frases_prontas_seguem_as_regras():
    from vaquinha import frases, gancho
    for nicho, banco in {**frases.POR_NICHO, "desconto": frases.COM_DESCONTO}.items():
        assert len(banco) >= 6
        for f in banco:
            assert gancho.validar(f, []) == f, (nicho, f)     # ≤6 palavras, sem número/emoji/urgência


def test_inferir_nicho_e_escolha_sem_repetir():
    from vaquinha import frases, gancho
    assert frases.inferir_nicho("Creatina Monohidratada 300g") == "suplementos"
    assert frases.inferir_nicho("Samsung Galaxy A57 5g") == "celulares"
    assert frases.inferir_nicho("Coisa desconhecida") == "geral"
    usados = list(frases.POR_NICHO["jogos"][:-1])
    assert gancho._pronta("jogos", None, usados) == frases.POR_NICHO["jogos"][-1]


def test_validar_barra_frase_ruim():
    from vaquinha import gancho
    assert gancho.validar("Corre que acaba!", []) == ""
    assert gancho.validar("Só R$ 99 hoje.", []) == ""
    assert gancho.validar("Levanta peso, não o preço", []) == "Levanta peso, não o preço."
    assert gancho.validar("Uma frase bem longa demais para o gancho aqui", []) == ""
    assert gancho.validar("Meu cofrinho aprovou.", ["meu cofrinho aprovou"]) == ""
    assert gancho.validar("Bom demais 🐮", []) == ""


def test_ia_usada_quando_ha_chave_e_cai_no_plano_b(monkeypatch):
    from vaquinha import gancho
    monkeypatch.setattr(config, "ANTHROPIC_KEY", "x")
    monkeypatch.setattr(gancho, "_pedir_a_ia", lambda *a: "  \"Levanta peso, não o preço.\" ")
    assert gancho.gerar("Creatina 300g", "suplementos") == ("Levanta peso, não o preço.", "ia")
    monkeypatch.setattr(gancho, "_pedir_a_ia", lambda *a: "CORRE QUE ACABA!!!")   # fora das regras 2x
    f, o = gancho.gerar("Creatina 300g", "suplementos")
    assert o == "pronta" and f in __import__("vaquinha.frases", fromlist=["x"]).POR_NICHO["suplementos"]
    def cai(*a): raise RuntimeError("sem rede")
    monkeypatch.setattr(gancho, "_pedir_a_ia", cai)
    assert gancho.gerar("Creatina 300g")[1] == "pronta"
    monkeypatch.setattr(config, "ANTHROPIC_KEY", "")
    assert gancho.gerar("Creatina 300g")[1] == "pronta"


def test_config_variavel_vazia_usa_padrao(monkeypatch):
    monkeypatch.setenv("QUALQUER_X", "")
    assert config._env("QUALQUER_X", "padrao") == "padrao"
