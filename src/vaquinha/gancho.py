"""Frase de gancho da vaquinha: IA (Haiku) com plano B de frases prontas por nicho."""
import random
import re

import requests

from . import config
from .frases import COM_DESCONTO, POR_NICHO, inferir_nicho

MAX_PALAVRAS = 6
PROIBIDAS = ("corre", "últimas", "ultimas", "só hoje", "so hoje", "acabando", "imperdível", "imperdivel",
             "urgente", "agora ou nunca", "não perca", "nao perca", "garanta", "estoque", "oferta relâmpago")

SISTEMA = """Você é a Vaquinha das Promoções: uma vaca mão de vaca assumida, de óculos redondos e lupa, \
que adora economizar e avisa o que vale a pena.

Escreva UMA frase de gancho em português do Brasil para um post de promoção.

Regras:
- No máximo 6 palavras.
- Fale do PRODUTO ou do que ele faz pela pessoa (use o nome e o nicho para ser específica).
- Tom leve e bem-humorado, com um trocadilho de vaca, pasto, lupa ou cofrinho de vez em quando (não sempre).
- Sem emoji, sem hashtag, sem aspas, sem números, sem preço.
- Não invente desconto, estoque, prazo ou qualidade que não foi informada.
- Sem urgência: nada de "corre", "últimas unidades", "só hoje", "imperdível".
- Não repita nem imite as frases recentes que vierem na mensagem.

Exemplos (produto -> frase):
Creatina 300g -> Levanta peso, não o preço.
Air fryer 12 litros -> Cozinha nova sem susto na conta.
Perfume masculino 100ml -> A lupa farejou esse perfume.
Livro Hábitos Atômicos -> Páginas que cabem no bolso.
Controle sem fio PS5 -> Joga mais, gasta menos.

Responda só com a frase."""


def validar(frase: str, recentes: list[str]) -> str:
    """Devolve a frase limpa se passar nas regras; senão string vazia."""
    f = (frase or "").strip().strip("\"'“”«»").splitlines()[0].strip() if (frase or "").strip() else ""
    if not f or len(f.split()) > MAX_PALAVRAS:
        return ""
    if re.search(r"\d|[#@]|[^\w\s.,!?:;'’\-–—ãõáéíóúâêôàçÃÕÁÉÍÓÚÂÊÔÀÇ]", f):  # números, hashtag, emoji
        return ""
    baixa = f.lower()
    if any(p in baixa for p in PROIBIDAS):
        return ""
    if baixa.rstrip(".!?") in {r.lower().rstrip(".!?") for r in recentes}:
        return ""
    return f if f[-1] in ".!?" else f + "."


def _pedir_a_ia(nome: str, nicho: str, loja: str, desconto: int | None, recentes: list[str]) -> str:
    linhas = [f"Produto: {nome[:150]}", f"Nicho: {nicho}", f"Loja: {loja or 'não informada'}"]
    if desconto:
        linhas.append(f"Desconto: {desconto}% abaixo do preço antigo informado pela loja")
    if recentes:
        linhas.append("Frases recentes (não repita): " + " | ".join(recentes[-8:]))
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": config.ANTHROPIC_KEY, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"},
        json={"model": config.MODELO_GANCHO, "max_tokens": 40, "temperature": 1.0, "system": SISTEMA,
              "messages": [{"role": "user", "content": "\n".join(linhas)}]},
        timeout=20)
    r.raise_for_status()
    return r.json()["content"][0]["text"]


def _pronta(nicho: str, desconto: int | None, recentes: list[str]) -> str:
    banco = list(POR_NICHO.get(nicho) or POR_NICHO["geral"])
    if desconto and desconto >= 20:
        banco += COM_DESCONTO  # só entra quando o desconto é real
    livres = [f for f in banco if f.lower().rstrip(".!?") not in {r.lower().rstrip(".!?") for r in recentes}]
    return random.choice(livres or banco)


def gerar(nome: str, nicho: str | None = None, loja: str = "", desconto: int | None = None,
          recentes: list[str] | None = None) -> tuple[str, str]:
    """(frase, origem) — origem é 'ia' ou 'pronta'. Nunca levanta erro."""
    recentes = recentes or []
    nicho = nicho or inferir_nicho(nome)
    if config.ANTHROPIC_KEY:
        for tentativa in range(2):
            try:
                frase = validar(_pedir_a_ia(nome, nicho, loja, desconto, recentes), recentes)
                if frase:
                    return frase, "ia"
                print(f"[gancho] IA devolveu frase fora das regras (tentativa {tentativa + 1}/2)")
            except Exception as e:  # noqa: BLE001 - qualquer falha cai no plano B
                print(f"[gancho] IA indisponível ({type(e).__name__}: {e})")
                break
    return _pronta(nicho, desconto, recentes), "pronta"
