"""
Notificaciones de monitoreo para errores en el procesamiento de operaciones.
Import lazy de Telegram para no romper el arranque de la API si Telegram falla.
"""
import logging

logger = logging.getLogger(__name__)


def notificar_error_telegram(id_registro, paso, error_msg, operador="", cliente=""):
    """
    Envía notificación de error al grupo de monitoreo con botón REINTENTAR.
    Si Telegram no está disponible (import/config), no hace nada (no-op).
    """
    try:
        from staging_routes.tgrm_routes import bot, monitoreo_errores_group_id
        from tools.tools_tgrm import define_inline_markup_reintentar
    except Exception as e:
        logger.debug("Telegram no disponible para notificar error: %s", e)
        return

    mensaje = (
        "⚠️ *FALLO EN OPERACIÓN*\n\n"
        f"*ID:* `{id_registro}`\n"
        f"*Paso:* {paso}\n"
        f"*Error:* {str(error_msg)[:300]}\n"
    )
    if operador:
        mensaje += f"*Operador:* {operador}\n"
    if cliente:
        mensaje += f"*Cliente:* {cliente}\n"

    try:
        bot.send_message(
            monitoreo_errores_group_id,
            mensaje,
            parse_mode="Markdown",
            reply_markup=define_inline_markup_reintentar(id_registro),
        )
    except Exception as e:
        logger.warning("Error enviando notificación a Telegram: %s", e)
