import requests

from . import config

API = "https://api.telegram.org/bot{token}/{metodo}"


def _chamar(metodo: str, **dados):
    r = requests.post(API.format(token=config.TELEGRAM_TOKEN, metodo=metodo),
                      json=dados, timeout=30)
    corpo = r.json()
    if not corpo.get("ok"):
        raise RuntimeError(f"Telegram {metodo}: {corpo.get('description')}")
    return corpo["result"]


def novas_mensagens(offset: int) -> list[dict]:
    return _chamar("getUpdates", offset=offset, timeout=0, allowed_updates=["message"])


def responder(chat_id, texto: str):
    _chamar("sendMessage", chat_id=chat_id, text=texto, disable_web_page_preview=True)


def publicar(legenda: str, foto: str | None):
    if foto:
        try:
            return _chamar("sendPhoto", chat_id=config.CANAL, photo=foto,
                           caption=legenda, parse_mode="HTML")
        except RuntimeError as e:
            print(f"[telegram] foto falhou ({e}); enviando só texto")
    return _chamar("sendMessage", chat_id=config.CANAL, text=legenda,
                   parse_mode="HTML", disable_web_page_preview=False)
