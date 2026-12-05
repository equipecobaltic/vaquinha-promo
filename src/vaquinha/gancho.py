"""Frase de gancho da vaquinha: IA (Haiku) com plano B local."""
import random
import re

import requests

from . import config

FRASES_RESERVA = [
    "Tá barato, vai por mim.", "Meu cofrinho aprovou.", "Preço de ontem, hoje.",
    "Não deixa pra depois.", "Achei, farejei, trouxe.", "Dinheiro no bolso, produto na mão.",
    "Esse eu levaria.", "A lupa não mente.", "Desconto de verdade.",
    "Corre que acaba.", "Cofrinho feliz, vaca feliz.", "Promoção que vale o pasto.",
    "Mão de vaca aprova.", "Barato sem ser ruim.", "Guardei a notícia pra você.",
    "Bom, bonito e baratinho.", "Pechincha confirmada.", "Esse preço não se repete.",
    "Dá pra economizar aqui.", "Já conferi a lupa.",
]

SISTEMA = (
    "Você é a Vaquinha das Promoções: uma vaca mão de vaca assumida, de óculos redondos "
    "e lupa, que adora economizar. Escreva UMA frase de gancho em português do Brasil, "
    "com no máximo 6 palavras, sobre o produto. Tom leve e bem-humorado, sem exagero. "
    "Sem emojis, sem hashtags, sem aspas, sem inventar preço ou desconto. "
    "Responda só com a frase."
)


def _limpar(txt: str) -> str:
    txt = txt.strip().strip("\"'“”").splitlines()[0].strip()
    return txt if 0 < len(txt.split()) <= 8 else ""


def gerar(nome_produto: str) -> str:
    if config.ANTHROPIC_KEY:
        try:
            r = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": config.ANTHROPIC_KEY,
                         "anthropic-version": "2023-06-01",
                         "content-type": "application/json"},
                json={"model": config.MODELO_GANCHO, "max_tokens": 40, "system": SISTEMA,
                      "messages": [{"role": "user", "content": nome_produto[:200]}]},
                timeout=20)
            r.raise_for_status()
            frase = _limpar(r.json()["content"][0]["text"])
            if frase:
                return frase
        except Exception as e:  # noqa: BLE001 - qualquer falha cai no plano B
            print(f"[gancho] IA indisponível ({e}); usando frase reserva")
    return random.choice(FRASES_RESERVA)
