"""
Bot de prueba: activo y responde /info con el chat_id del grupo o chat.
Útil para obtener NOTIFICACIONES_CC_GROUP_ID: añadí el bot al grupo, mandá /info y copiá el ID.

Uso (desde la raíz back/):
  set ENIAC_ENV=staging
  python scripts/test_envio_notificaciones_cc.py

Luego en Telegram, en el grupo donde está el bot, escribí: /info
"""
import os
import sys

# Cargar entorno antes de importar config
if "ENIAC_ENV" not in os.environ:
    os.environ["ENIAC_ENV"] = "staging"

# Asegurar que se resuelvan imports desde la raíz del proyecto (back)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)

import telebot
from staging_routes.config import TELEGRAM_TOKEN

bot = telebot.TeleBot(TELEGRAM_TOKEN)


@bot.message_handler(commands=["info"])
def cmd_info(message):
    chat = message.chat
    tipo = chat.type  # private, group, supergroup, channel
    titulo = getattr(chat, "title", "") or "(privado)"
    info = (
        f"📋 Chat info\n"
        f"• chat_id: {chat.id}\n"
        f"• tipo: {tipo}\n"
        f"• nombre: {titulo}\n\n"
        f"Para NOTIFICACIONES_CC_GROUP_ID usá: {chat.id}"
    )
    bot.reply_to(message, info)


def main():
    print(f"ENIAC_ENV = {os.environ.get('ENIAC_ENV')}")
    print("Bot activo. Escribí /info en el grupo para ver el chat_id.")
    print("Ctrl+C para salir.\n")
    bot.infinity_polling()


if __name__ == "__main__":
    main()
