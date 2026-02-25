"""
API para recepción de operaciones.
Procesamiento asíncrono vía cola y workers con checkpointing y monitoreo.
"""
import os
import sys
import logging

from flask import Flask, request, jsonify
from flask_cors import CORS, cross_origin

from staging_routes.db_routes import conn
from tools.tools_tiempo import get_actual_date
from tools_db.tablas_gral import insertar_registro_gral
from tools_db.tablas_imagenes import insertar_registro_imagen
from tools_planillas.tools_base_gral import conectar_sheet_db
from tools.queue_worker import encolar_registro, encolar_pendientes, iniciar_workers

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# -----------------------------
# Validación de entorno
# -----------------------------
if "ENIAC_ENV" not in os.environ:
    print("=" * 60)
    print("ERROR: ENIAC_ENV no está establecido")
    print("=" * 60)
    print("Este script debe ejecutarse desde arranque.py con el entorno especificado")
    print("Ejemplo: python arranque.py production")
    print("=" * 60)
    sys.exit(1)

ENIAC_ENV = os.environ.get("ENIAC_ENV", "staging").lower()


# -----------------------------
# App + CORS global (incluye errores 4xx/5xx)
# -----------------------------
app = Flask(__name__)
CORS(app)

# Para debug: permitir todo. Si querés cerrar por entorno, ajustá origins según tu necesidad.
# Nota: si usás credentials en el frontend (cookies), NO uses "*".
CORS(
    app,
    resources={r"/*": {"origins": "*"}},
    allow_headers=["Content-Type", "Authorization"],
    methods=["GET", "POST", "OPTIONS"],
)

# Conexión a Sheets (si falla en staging, lo vas a ver en logs)
sheet_bd = conectar_sheet_db()
iniciar_workers(sheet_bd, num_workers=4)
encolar_pendientes()


# -----------------------------
# Error handler (CORS en 500 para que el browser no reporte CORS en fallos)
# -----------------------------
@app.errorhandler(Exception)
def handle_exception(e):
    logger.exception(e)
    resp = jsonify({"error": "Internal Server Error", "detail": str(e)})
    resp.status_code = 500
    # Asegurar CORS en errores (evita que el browser muestre "CORS error" cuando es 500)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return resp


# -----------------------------
# Utils de validación
# -----------------------------
def _validar_data(data):
    """Valida estructura y retorna (operador, cliente, comanda, impasse) o raise."""
    if not data or not isinstance(data, dict):
        raise ValueError("JSON inválido o vacío")
    operador = data.get("operador")
    cliente = data.get("cliente")
    comanda = data.get("comanda")
    impasse = data.get("impasse")
    if not operador or not cliente:
        raise ValueError("Faltan operador o cliente")
    if not isinstance(comanda, list):
        raise ValueError("comanda debe ser una lista")
    return operador, cliente, comanda, impasse


@app.route("/recibir_operacion", methods=["POST"])
@cross_origin()
def recibir_diccionario():
    """Recibe operación, inserta en BD, encola para procesamiento."""
    logger.info("=" * 60)
    logger.info(f"POST /recibir_operacion - IP: {request.remote_addr}")
    
    try:
        data = request.get_json(silent=True)
        operador, cliente, comanda, impasse = _validar_data(data)
        logger.info(f"Operador: {operador} | Cliente: {cliente} | Operaciones: {len(comanda)}")
    except ValueError as e:
        logger.error(f"Error en validación: {str(e)}")
        return jsonify({"error": str(e)}), 400

    # Insertar registro general
    try:
        registro_id = insertar_registro_gral(conn, get_actual_date(), data, "-")
        logger.info(f"Registro general creado: ID {registro_id}")
    except Exception as e:
        logger.exception(f"Error insertando registro: {e}")
        return jsonify({"error": "Fallo al insertar registro", "detail": str(e)}), 500

    # Procesar imágenes
    total_imagenes = 0
    for operacion in data["comanda"]:
        if not isinstance(operacion, dict):
            continue
        detalles = operacion.get("detalles", {})
        if isinstance(detalles, dict) and "imagenes" in detalles:
            imagenes = detalles.get("imagenes") or []
            logger.info(f"Procesando {len(imagenes)} imagen(es) para operación: {operacion.get('operacion', 'N/A')}")
            for imagen in imagenes:
                if isinstance(imagen, dict) and "src" in imagen:
                    try:
                        insertar_registro_imagen(conn, registro_id, operacion.get("operacion", ""), imagen["src"])
                        total_imagenes += 1
                    except Exception as e:
                        logger.warning(f"Error guardando imagen: {e}")
    
    if total_imagenes > 0:
        logger.info(f"Total imágenes guardadas: {total_imagenes}")

    # Encolar para procesamiento
    encolar_registro(registro_id)
    logger.info(f"✓ Operación encolada para procesamiento | registro_id: {registro_id} | Operaciones: {len(comanda)} | Imágenes: {total_imagenes}")
    logger.info("=" * 60)
    
    return jsonify({"ok": True, "registro_id": registro_id}), 200


@app.route("/reintentar_operacion", methods=["POST"])
@cross_origin()
def reintentar_operacion():
    """Reintenta procesar un registro fallido (status ERROR)."""
    registro_id = request.args.get("id") or (request.get_json(silent=True) or {}).get("id")
    if not registro_id:
        return jsonify({"error": "Falta id"}), 400
    try:
        registro_id = int(registro_id)
    except (TypeError, ValueError):
        return jsonify({"error": "id inválido"}), 400

    from tools_db.tablas_gral import obtener_registro_por_id, resetear_registro_para_reintento

    registro = obtener_registro_por_id(conn, registro_id)
    if not registro:
        return jsonify({"error": "Registro no encontrado"}), 404
    if registro[3] != "ERROR":
        return jsonify({"error": "Solo se pueden reintentar registros con status ERROR"}), 400

    intentos = registro[7] if len(registro) > 7 else 1
    if intentos >= 5:
        return jsonify({"error": "Máximo de reintentos alcanzado"}), 400

    resetear_registro_para_reintento(conn, registro_id)
    encolar_registro(registro_id)
    return jsonify({"ok": True, "registro_id": registro_id}), 200


if __name__ == "__main__":
    from staging_routes.config import API_PORT

    # debug=True te muestra más logs; en prod usualmente va False
    app.run(debug=True, host="0.0.0.0", port=API_PORT)
