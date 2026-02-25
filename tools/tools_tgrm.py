from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup


def define_inline_markup_reintentar(id_registro):
    """Botón REINTENTAR para reprocesar operación fallida (callback_data limit 64 bytes)."""
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("REINTENTAR", callback_data=f"REINT:{id_registro}"))
    return markup


def define_inline_markup(opciones):
    markup = InlineKeyboardMarkup()
    markup.row_width = len(opciones)
    for x in opciones:
        markup.add(InlineKeyboardButton(x, callback_data=x))
    return markup

def define_inline_markup_with_text(opciones,text):
    markup = InlineKeyboardMarkup()
    markup.row_width = len(opciones)
    for x in opciones:
        markup.add(InlineKeyboardButton(x, callback_data=[x,text]))
    return markup
