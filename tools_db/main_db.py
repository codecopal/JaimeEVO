#LIBRERIAS
import sqlite3
from sqlite3 import Error

#IMPORTAR TABLAS
from tools_db.tablas_imagenes import crear_tabla_imagenes
from tools_db.tablas_gral import crear_tabla_registro_gral
from tools_db.tablas_cambio import crear_tabla_registro_cambio
from tools_db.tablas_comision import crear_tabla_registro_comision
from tools_db.tablas_cripto import crear_tablas_cripto
from tools_db.tablas_logisticas import crear_tabla_logistica_unificada
from tools_db.tablas_retiro_interno import crear_tabla_retiro_interno
from tools_db.tablas_transferencia_internacional import crear_tabla_transferencia_internacional
from tools_db.tablas_transferencia_nacional import crear_tabla_transferencia_nacional
from tools_db.tablas_pp_transferencias import crear_tabla_transferencia_pp
from tools_db.tablas_pp_efectivo import crear_tabla_efectivo_pp 

def create_connection(database=None):
    # Importar DATABASE_PATH desde config.py
    # Si se pasa un database explícito, usarlo (para compatibilidad)
    if database is None:
        from staging_routes.config import DATABASE_PATH
        database = str(DATABASE_PATH)

    conn = None
    try:
        conn = sqlite3.connect(database, check_same_thread=False)
        print(f"Connected to {database} successfully.")
    except Error as e:
        print(f"Error al conectar a la base de datos {database}: {e}")
    return conn

def start_db(conn):

    if conn is not None:
        # TABLAS CIRCUITO PRODUCTIVO
        crear_tabla_imagenes(conn)
        crear_tabla_registro_gral(conn)
        # TABLAS ESTADISTICA
        crear_tabla_registro_cambio(conn)
        crear_tabla_registro_comision(conn)
        crear_tablas_cripto(conn)
        crear_tabla_logistica_unificada(conn)
        crear_tabla_retiro_interno(conn)
        crear_tabla_transferencia_internacional(conn)
        crear_tabla_transferencia_nacional(conn)
        crear_tabla_transferencia_pp(conn)
        crear_tabla_efectivo_pp(conn)
        
    else:
        print("Error! Cannot create the database connection.")

