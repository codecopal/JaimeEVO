"""
Notificaciones de monitoreo para errores en el procesamiento de operaciones.
Import lazy de Telegram para no romper el arranque de la API si Telegram falla.
"""
import logging
import traceback
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def notificar_error_a_monitoreo(exc: BaseException, contexto: str = "") -> None:
    """
    Envía al grupo de monitoreo un mensaje con:
      - Error
      - Archivo y línea dentro del repositorio (evitando site-packages)
      - Línea de código

    No lanza nunca: si algo falla al notificar, solo se loguea.
    """
    try:
        from staging_routes.tgrm_routes import bot, monitoreo_errores_group_id
    except Exception as e:
        logger.debug("Telegram no disponible para notificar error: %s", e)
        return

    if not (monitoreo_errores_group_id or "").strip():
        return

    # Raíz del proyecto (back/) para mostrar rutas relativas legibles
    try:
        project_root = Path(__file__).resolve().parents[1]
    except Exception:
        project_root = None

    archivo = ""
    linea_num = ""
    linea_codigo = ""
    funcion = ""

    tb_list = traceback.extract_tb(exc.__traceback__)
    frame_elegido = None
    if tb_list:
        # Buscar el último frame que NO sea de site-packages / stdlib
        for frame in reversed(tb_list):
            fn = frame.filename or ""
            if "site-packages" in fn:
                continue
            if os.path.basename(os.path.dirname(fn)).startswith("Python"):
                continue
            frame_elegido = frame
            break
        # Si no encontramos uno "propio", usar el último
        if frame_elegido is None:
            frame_elegido = tb_list[-1]

    if frame_elegido:
        archivo_abs = Path(frame_elegido.filename).resolve()
        if project_root:
            try:
                archivo = str(archivo_abs.relative_to(project_root))
            except ValueError:
                archivo = str(archivo_abs)
        else:
            archivo = str(archivo_abs)

        linea_num = str(frame_elegido.lineno)
        linea_codigo = (frame_elegido.line or "").strip()[:200]
        funcion = frame_elegido.name or ""

    err_msg = str(exc).replace("_", " ").strip()[:400]
    ctx = f"[{contexto}] " if contexto else ""

    mensaje = (
        f"⚠️ Error {ctx}\n\n"
        f"• Error: {err_msg}\n\n"
        f"• Archivo: {archivo}\n"
        f"• Función: {funcion}\n"
        f"• Línea: {linea_num}\n"
    )
    if linea_codigo:
        mensaje += f"• Código: {linea_codigo}\n"

    try:
        bot.send_message(monitoreo_errores_group_id.strip(), mensaje)
    except Exception as e:
        logger.warning("No se pudo enviar error a monitoreo Telegram: %s", e)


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
