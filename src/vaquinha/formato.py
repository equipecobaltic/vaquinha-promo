"""Monta a legenda do post no estilo do canal (HTML do Telegram)."""
from html import escape


def moeda(v: float) -> str:
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def montar_legenda(nome: str, preco: float | None, preco_antigo: float | None,
                   link: str, gancho: str, loja: str = "") -> str:
    linhas = [f"🐮 <i>{escape(gancho)}</i>", "", f"<b>{escape(nome[:110])}</b>", ""]
    if preco is not None:
        linha = f"💰 <b>{moeda(preco)}</b>"
        if preco_antigo and preco_antigo > preco:
            desc = round((1 - preco / preco_antigo) * 100)
            linha += f"  <s>{moeda(preco_antigo)}</s> ({desc}% off)"
        linhas.append(linha)
    linhas.append(f"🛒 {escape(loja)}" if loja else "")
    linhas.append(f"👉 {link}")
    linhas += ["", "<i>Link de afiliado: o preço pode mudar a qualquer hora.</i>"]
    return "\n".join(l for i, l in enumerate(linhas) if l or i in (1, 3, len(linhas) - 2))
