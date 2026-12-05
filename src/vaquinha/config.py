import os


def _env(nome: str, padrao: str = "") -> str:
    return (os.environ.get(nome) or padrao).strip()  # variável vazia = usa o padrão


TELEGRAM_TOKEN = _env("TELEGRAM_BOT_TOKEN")
CANAL = _env("TELEGRAM_CANAL", "@vaquinhapromo")
DONO_ID = _env("TELEGRAM_DONO_ID")          # só mensagens desse chat entram na fila
ANTHROPIC_KEY = _env("ANTHROPIC_API_KEY")
MODELO_GANCHO = _env("MODELO_GANCHO", "claude-haiku-5-5")
AMAZON_TAG = _env("AMAZON_TAG")             # ex.: vaquinha-20
ML_TOOL = _env("ML_MATT_TOOL")              # id de afiliado do Mercado Livre
ML_WORD = _env("ML_MATT_WORD")
SHOPEE_APP_ID = _env("SHOPEE_APP_ID")
SHOPEE_SECRET = _env("SHOPEE_SECRET")
LIMITE_DIA = int(_env("LIMITE_DIA", "20"))
ARQUIVO_ESTADO = _env("ARQUIVO_ESTADO", "data/estado.json")
PASTA_LISTAS = _env("PASTA_LISTAS", "listas")
DIAS_ENTRE_REPOSTS = int(_env("DIAS_ENTRE_REPOSTS", "14"))
MIN_DESCONTO = int(_env("MIN_DESCONTO", "15"))   # % mínimo sobre o preço antigo (só itens de lista)
MIN_NOTA = float(_env("MIN_NOTA", "4.3"))
