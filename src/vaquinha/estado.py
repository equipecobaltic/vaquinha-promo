"""Estado persistente em JSON (fila, links já postados, contagem diária)."""
import copy
import json
from datetime import date
from pathlib import Path

PADRAO = {"offset": 0, "fila": [], "postados": [], "dia": "", "postados_hoje": 0,
          "lista_post": {}, "nicho_idx": 0, "ganchos": []}


class Estado:
    def __init__(self, caminho: str | Path):
        self.caminho = Path(caminho)
        self.dados = copy.deepcopy(PADRAO)
        if self.caminho.exists():
            self.dados.update(json.loads(self.caminho.read_text(encoding="utf-8")))

    def salvar(self):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self.caminho.write_text(
            json.dumps(self.dados, ensure_ascii=False, indent=1), encoding="utf-8"
        )

    # --- contagem diária ---
    def virar_dia(self, hoje: date):
        if self.dados["dia"] != hoje.isoformat():
            self.dados["dia"] = hoje.isoformat()
            self.dados["postados_hoje"] = 0

    @property
    def postados_hoje(self) -> int:
        return self.dados["postados_hoje"]

    def registrar_post(self, chave: str):
        self.dados["postados_hoje"] += 1
        self.dados["postados"] = (self.dados["postados"] + [chave])[-2000:]

    # --- fila ---
    def ja_visto(self, chave: str) -> bool:
        return chave in self.dados["postados"] or any(
            i["chave"] == chave for i in self.dados["fila"]
        )

    def enfileirar(self, item: dict) -> bool:
        if self.ja_visto(item["chave"]):
            return False
        self.dados["fila"].append(item)
        return True

    def lembrar_gancho(self, frase: str):
        self.dados["ganchos"] = (self.dados["ganchos"] + [frase])[-30:]

    def enfileirar_lista(self, item: dict) -> bool:
        """Itens de lista podem repetir (com intervalo); só não podem estar já na fila."""
        if any(i["chave"] == item["chave"] for i in self.dados["fila"]):
            return False
        self.dados["fila"].append(item)
        return True

    def proximo(self) -> dict | None:
        return self.dados["fila"].pop(0) if self.dados["fila"] else None

    @property
    def offset(self) -> int:
        return self.dados["offset"]

    @offset.setter
    def offset(self, v: int):
        self.dados["offset"] = v
