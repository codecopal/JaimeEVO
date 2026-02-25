"""
Composition root: resuelve el procesador de comandas y las dependencias de Telegram
de forma aislada. Si el puente o Telegram fallan al cargar, la API puede arrancar
y el worker usa fallbacks (marcar error en BD, no enviar a Telegram).
"""
import logging
from typing import Callable, Optional, Tuple, Any

logger = logging.getLogger(__name__)

# Cache del procesador de comandas: callable (id_registro, comanda_str) -> None
_processor_cache: Optional[Callable[[int, str], None]] = None
# Cache de dependencias Telegram: (bot, stats_id) o (None, None)
_telegram_cache: Optional[Tuple[Any, Any]] = None


def get_comanda_processor(conn):
    """
    Devuelve el procesador de comandas (start_puente) o un fallback si no se puede cargar.
    El fallback marca el registro en ERROR en BD sin usar Telegram ni planillas.
    Se cachea el resultado para no reintentar en cada ejecución.
    """
    global _processor_cache
    if _processor_cache is not None:
        return _processor_cache

    try:
        from puente.proceso_puente import start_puente
        _processor_cache = start_puente
        logger.info("Procesador de comandas (puente) cargado correctamente")
        return _processor_cache
    except Exception as e:
        logger.exception("No se pudo cargar el procesador de comandas (puente/Telegram/planillas): %s", e)

        def _fallback(id_registro: int, comanda_str: str) -> None:
            from tools_db.tablas_gral import marcar_error_registro
            msg = "Processor not available (check server logs for import/connection errors)"
            marcar_error_registro(conn, id_registro, "START_PUENTE", msg)
            logger.warning("Registro %s marcado en ERROR: procesador no disponible", id_registro)
            raise RuntimeError(msg)

        _processor_cache = _fallback
        return _processor_cache


def get_telegram_deps() -> Tuple[Any, Any]:
    """
    Devuelve (bot, stats_id) para Telegram, o (None, None) si no se puede cargar.
    Permite que la API arranque aunque Telegram esté mal configurado.
    Se cachea el resultado.
    """
    global _telegram_cache
    if _telegram_cache is not None:
        return _telegram_cache

    try:
        from staging_routes.tgrm_routes import bot, stats_id
        _telegram_cache = (bot, stats_id)
        return _telegram_cache
    except Exception as e:
        logger.warning("Telegram no disponible (config/import): %s", e)
        _telegram_cache = (None, None)
        return _telegram_cache
