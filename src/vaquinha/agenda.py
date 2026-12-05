"""Decide quantos posts sair em cada ciclo (janela de horário + limite diário)."""
from datetime import datetime

HORA_INICIO = 8   # primeiro ciclo do dia
HORA_FIM = 22     # último ciclo (exclusivo)
LIMITE_DIA = 20


def posts_neste_ciclo(agora: datetime, postados_hoje: int, fila: int,
                      limite: int = LIMITE_DIA) -> int:
    """Espalha os posts do dia pela janela: 1 por ciclo de 30 min.

    São 28 ciclos entre 8h e 22h; o limite diário corta o excesso.
    Quando a fila está grande, o 'ritmo' libera 1 extra de vez em quando,
    para não sobrar post na fila no fim do dia.
    """
    if not (HORA_INICIO <= agora.hour < HORA_FIM):
        return 0
    restante = limite - postados_hoje
    if restante <= 0 or fila <= 0:
        return 0
    ciclos_passados = (agora.hour - HORA_INICIO) * 2 + (1 if agora.minute >= 30 else 0)
    total_ciclos = (HORA_FIM - HORA_INICIO) * 2
    meta_ate_agora = round(limite * (ciclos_passados + 1) / total_ciclos)
    devidos = max(meta_ate_agora - postados_hoje, 0)
    return min(devidos, restante, fila, 2)
