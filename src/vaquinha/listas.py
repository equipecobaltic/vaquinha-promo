"""Listas de compras por nicho: um arquivo .txt por nicho, um link por linha."""
import unicodedata
from datetime import date, timedelta
from pathlib import Path

from . import config
from .estado import Estado
from .parser import chave_de, identificar_loja, limpar_url

NICHOS = {
    "celulares": "Celulares",
    "perfumes": "Perfumes",
    "casa": "Itens de casa",
    "suplementos": "Suplementos (maromba)",
    "livros": "Livros",
    "comidas": "Comidas",
    "jogos": "Jogos (PS5, controles, jogos)",
    "beleza": "Beleza (cremes, shampoo, barbeador...)",
}
APELIDOS = {
    "celular": "celulares", "perfume": "perfumes", "itens de casa": "casa", "maromba": "suplementos",
    "suplemento": "suplementos", "whey": "suplementos", "creatina": "suplementos", "livro": "livros",
    "comida": "comidas", "jogo": "jogos", "game": "jogos", "games": "jogos", "ps5": "jogos",
}
CABECALHO = ("# {titulo}\n# Um link por linha (Amazon, Mercado Livre...). Linhas com # são ignoradas.\n"
             "# O bot lê o preço do dia na hora de postar e não repete o mesmo produto por {dias} dias.\n")


def achar_nicho(texto: str) -> str | None:
    t = unicodedata.normalize("NFKD", texto.lower().strip()).encode("ascii", "ignore").decode()
    return t if t in NICHOS else APELIDOS.get(t)


def _arquivo(nicho: str) -> Path:
    return Path(config.PASTA_LISTAS) / f"{nicho}.txt"


chave = chave_de


def ler(nicho: str) -> list[str]:
    f = _arquivo(nicho)
    if not f.exists():
        return []
    return [l.strip() for l in f.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.strip().startswith("#")]


def adicionar(nicho: str, url: str) -> bool:
    """False se o link já está na lista."""
    if chave(url) in {chave(u) for u in ler(nicho)}:
        return False
    f = _arquivo(nicho)
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        f.write_text(CABECALHO.format(titulo=NICHOS[nicho], dias=config.DIAS_ENTRE_REPOSTS), encoding="utf-8")
    with f.open("a", encoding="utf-8") as fh:
        fh.write(url.strip() + "\n")
    return True


def resumo() -> str:
    return "\n".join(f"• {nome}: {len(ler(n))} link(s)  → /add {n} <link>" for n, nome in NICHOS.items())


def proximo_item(est: Estado, hoje: date) -> dict | None:
    """Próximo produto da lista (rodando entre nichos) que não saiu nos últimos dias."""
    nichos = list(NICHOS)
    corte = hoje - timedelta(days=config.DIAS_ENTRE_REPOSTS)
    for passo in range(len(nichos)):
        idx = (est.dados["nicho_idx"] + passo) % len(nichos)
        nicho = nichos[idx]
        candidatos = []
        for url in ler(nicho):
            k = chave(url)
            ultimo = est.dados["lista_post"].get(k)
            if ultimo and date.fromisoformat(ultimo) > corte:
                continue
            candidatos.append((ultimo or "", url, k))
        if candidatos:
            _, url, k = min(candidatos)  # o que está há mais tempo sem sair
            est.dados["nicho_idx"] = (idx + 1) % len(nichos)
            loja = identificar_loja(url)
            if not loja:
                continue
            return {"chave": k, "url": limpar_url(url), "loja": loja, "nicho": nicho, "da_lista": True}
    return None


def marcar(est: Estado, k: str, hoje: date, falhou: bool = False):
    """Registra a data. Se falhou, deixa para tentar de novo amanhã."""
    dia = hoje - timedelta(days=config.DIAS_ENTRE_REPOSTS - 1) if falhou else hoje
    est.dados["lista_post"][k] = dia.isoformat()

