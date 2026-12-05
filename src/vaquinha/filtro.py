"""Regras de qualidade para produtos que vêm das listas."""
from . import config
from .produto import Produto


def aprova(p: Produto) -> tuple[bool, str]:
    """(ok, motivo). Exige nome e preço; desconto mínimo; nota mínima se a página mostrar."""
    if not p.nome or p.preco is None:
        return False, "sem nome ou preço"
    if not p.preco_antigo:
        return False, "sem preço antigo (não dá para provar desconto)"
    desconto = round((1 - p.preco / p.preco_antigo) * 100)
    if desconto < config.MIN_DESCONTO:
        return False, f"desconto de {desconto}% (mínimo {config.MIN_DESCONTO}%)"
    if p.nota is not None and p.nota < config.MIN_NOTA:
        return False, f"nota {p.nota:.1f} (mínimo {config.MIN_NOTA})"
    return True, f"{desconto}% off" + (f", nota {p.nota:.1f}" if p.nota is not None else ", nota não informada")
