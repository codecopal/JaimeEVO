"""
Cola y workers para procesamiento asíncrono de operaciones con checkpointing.
"""
import ast
import logging
import queue
import threading

from staging_routes.db_routes import conn
from tools.tools_monitoreo import notificar_error_telegram
from tools.tools_resumenes import generar_resumen
from tools.tools_tiempo import get_actual_date
from tools_db.tablas_gral import (
    actualizar_last_step,
    actualizar_registro_gral_a_grupos,
    marcar_error_registro,
    obtener_registro_por_id,
)
from tools_planillas.tools_base_gral import cargar_operacion
from core.processing import get_comanda_processor, get_telegram_deps

logger = logging.getLogger(__name__)

# Cola global de IDs de registro a procesar
_cola_registros = queue.Queue()


def _construir_new_data(data):
    """Construye new_data (sin imágenes) a partir del dict parseado."""
    new_data = {
        "operador": data["operador"],
        "cliente": data["cliente"],
        "comanda": [],
        "impasse": data.get("impasse", ""),
    }
    for operacion in data["comanda"]:
        new_dict_comanda = {"operacion": operacion["operacion"], "detalles": {}}
        for key, value in operacion.get("detalles", {}).items():
            if key != "imagenes":
                new_dict_comanda["detalles"][key] = value
        new_data["comanda"].append(new_dict_comanda)
    return new_data


def _parsear_comanda(comanda_str):
    """Parsea la comanda almacenada como string."""
    return ast.literal_eval(comanda_str.replace("None", "''"))


def _procesar_registro(id_registro, sheet_bd):
    """
    Procesa un registro paso a paso con checkpointing.
    En caso de error: marca en BD y notifica por Telegram.
    """
    registro = obtener_registro_por_id(conn, id_registro)
    if not registro:
        logger.error(f"Registro {id_registro} no encontrado")
        return

    # id=0, date=1, comanda=2, status=3, last_step=4, error_message=5, error_at=6, intentos=7
    comanda_str = registro[2]
    try:
        data = _parsear_comanda(comanda_str)
    except Exception as e:
        marcar_error_registro(conn, id_registro, "PARSE_COMANDA", str(e))
        notificar_error_telegram(id_registro, "PARSE_COMANDA", str(e))
        return

    new_data = _construir_new_data(data)
    operador = new_data["operador"]
    cliente = new_data["cliente"]

    def _paso_telegram_stats():
        bot, stats_id = get_telegram_deps()
        if bot and stats_id:
            bot.send_message(stats_id, generar_resumen(operador, cliente, new_data))
        else:
            logger.debug("Telegram no disponible, omitiendo TELEGRAM_STATS")

    def _paso_start_puente():
        get_comanda_processor(conn)(id_registro, comanda_str)

    pasos = [
        ("TELEGRAM_STATS", _paso_telegram_stats),
        ("CARGAR_OPERACION", lambda: cargar_operacion(sheet_bd, new_data)),
        ("START_PUENTE", _paso_start_puente),
    ]

    for paso_nombre, paso_fn in pasos:
        try:
            actualizar_last_step(conn, id_registro, paso_nombre)
            paso_fn()
        except Exception as e:
            logger.exception(f"Error en {paso_nombre} para registro {id_registro}: {e}")
            marcar_error_registro(conn, id_registro, paso_nombre, str(e))
            notificar_error_telegram(id_registro, paso_nombre, str(e), operador, cliente)
            return

    actualizar_registro_gral_a_grupos(conn, id_registro)
    logger.info(f"Registro {id_registro} procesado correctamente")


def _worker_loop(sheet_bd):
    """Loop del worker: consume de la cola y procesa."""
    while True:
        try:
            id_registro = _cola_registros.get()
            if id_registro is None:
                break
            _procesar_registro(id_registro, sheet_bd)
        except Exception as e:
            logger.exception(f"Error en worker: {e}")
        finally:
            _cola_registros.task_done()


def encolar_registro(id_registro):
    """Encola un ID de registro para procesamiento."""
    _cola_registros.put(id_registro)


def iniciar_workers(sheet_bd, num_workers=4):
    """Inicia los workers en background."""
    for i in range(num_workers):
        t = threading.Thread(target=_worker_loop, args=(sheet_bd,), daemon=True)
        t.start()
    logger.info(f"Workers iniciados: {num_workers}")


def encolar_pendientes():
    """Encola todos los registros con status '-' (pendientes) al iniciar."""
    from tools_db.tablas_gral import obtener_registros_gral_pendientes

    registros = obtener_registros_gral_pendientes(conn)
    for r in registros:
        encolar_registro(r[0])
    if registros:
        logger.info(f"Encolados {len(registros)} registros pendientes")
