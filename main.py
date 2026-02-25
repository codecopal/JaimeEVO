"""
Fallback de recuperación: procesa registros pendientes cuando la API no está corriendo.

El procesamiento normal es vía cola en conexion/api.py (workers).
Ejecutar este script solo si la API está caída y hay registros con status '-'.
"""
# Establecer ENIAC_ENV antes de cualquier importación para asegurar que config.py use el entorno correcto
import os
import sys

# ENIAC_ENV debe estar establecido antes de importar cualquier módulo que use config.py
if 'ENIAC_ENV' not in os.environ:
    print("=" * 60)
    print("ERROR: ENIAC_ENV no está establecido")
    print("=" * 60)
    print("Este script debe ejecutarse desde arranque.py con el entorno especificado")
    print("Ejemplo: python arranque.py production")
    print("=" * 60)
    sys.exit(1)

# Librerias de manejo de datos
import time

from staging_routes.db_routes import conn
from core.processing import get_comanda_processor
from tools_db.tablas_gral import (
    actualizar_registro_gral_a_grupos,
    obtener_registros_gral_pendientes,
)

if __name__ == "__main__":
    print("Modo fallback: procesando pendientes (ejecutar solo si la API está caída)")
    procesar = get_comanda_processor(conn)
    while True:
        registros = obtener_registros_gral_pendientes(conn)
        for registro in registros:
            try:
                procesar(registro[0], registro[2])
                actualizar_registro_gral_a_grupos(conn, registro[0])
            except Exception as e:
                print(f"Error en registro {registro[0]}: {e}")
        time.sleep(10)
