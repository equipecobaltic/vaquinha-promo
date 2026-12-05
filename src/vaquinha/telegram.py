import time

import requests

from . import config

API = "https://api.telegram.org/bot{token}/{metodo}"


def _chamar(metodo: str, **dados):
    """Chama a API do Telegram; tenta 4 vezes se a conexão cair."""
    ultimo = None
    for tentativa in range(4):
        try:
            r = requests.post(API.format(token=config.TELEGRAM_TOKEN, metodo=metodo),
                              json=dados, timeout=30)
            break
        except (requests.ConnectionError, requests.Timeout) as e:
            ultimo = e
            print(f"[telegram] {metodo}: conexão falhou ({type(e).__name__}); tentativa {tentativa + 1}/4")
            time.sleep(2 * (tentativa + 1))
    else:
        raise RuntimeError(f"Telegram {metodo}: sem conexão após 4 tentativas") from ultimo
    corpo = r.json()
    if not corpo.get("ok"):
        raise RuntimeError(f"Telegram {metodo}: {corpo.get('description')}")
    return corpo["result"]


def novas_mensagens(offset: int) -> list[dict]:
    return _chamar("getUpdates", offset=offset, timeout=0, allowed_updates=["message"])


def responder(chat_id, texto: str):
    """Aviso ao dono: se falhar, não derruba o ciclo."""
    try:
        _chamar("sendMessage", chat_id=chat_id, text=texto, disable_web_page_preview=True)
    except RuntimeError as e:
        print(f"[telegram] resposta não enviada: {e}")


def publicar(legenda: str, foto: str | None):
    if foto:
        try:
            return _chamar("sendPhoto", chat_id=config.CANAL, photo=foto,
                           caption=legenda, parse_mode="HTML")
        except RuntimeError as e:
            print(f"[telegram] foto falhou ({e}); enviando só texto")
    return _chamar("sendMessage", chat_id=config.CANAL, text=legenda,
                   parse_mode="HTML", disable_web_page_preview=False)
