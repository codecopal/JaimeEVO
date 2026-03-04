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

# Herramientas para procesar informacion de strings
from tools.tools_tgrm import define_inline_markup
from tools.tools_tiempo import get_actual_time
from tools.tools_datos import convertir_string_a_dicc
from tools.tools_resumenes import generar_resumen
from puente.proceso_puente import *
import time

# Herramientas oara obtener rutas de prueba
from staging_routes.operaciones_op import *
from staging_routes.tgrm_routes import *
from staging_routes.vars import *

#Herramientas de conexion a planillas
from tools_planillas.tools_aprobaciones import (
    obtener_db_aprobaciones,
    modificar_spreadsheet_aprobaciones,
    imprimir_comanda_desde_string,
    enviar_notificacion_resolucion_cc,
)

#Herramientas puente hacia circuito operativo
from puente.proceso_puente import procesar_aprobacion, procesar_desaprobacion, procesar_cancelacion
from tools.tools_monitoreo import notificar_error_a_monitoreo

# Importar ID de la hoja de Google Sheets
from staging_routes.config import SAMPLE_SPREADSHEET_ID_APROBACIONES




print("Iniciado chequeo aprobaciones.")
print("------------------------------")
print(f"Google Sheet ID utilizado: {SAMPLE_SPREADSHEET_ID_APROBACIONES}")
print("------------------------------")

n = 0
while True:
    try:
        n += 1
        print("Ciclo " + str(n) + " de aprobaciones corriendo:\n")

        valores_de_planilla = obtener_db_aprobaciones()
        numero_registro = 5

        for celdas in valores_de_planilla:
            columna_A = celdas[0]
            columna_B = celdas[1]
            columna_C = celdas[2]
            columna_D = celdas[3]
            columna_E = celdas[4]
            columna_F = celdas[5]
            columna_G = celdas[6]
            columna_H = celdas[7]
            columna_I = celdas[8]
            columna_J = celdas[9]
            columna_K = celdas[10]
            columna_L = celdas[11]
            columna_M = celdas[12]
            columna_N = celdas[13]
            columna_O = celdas[14]
            columna_P = celdas[15]
            columna_Q = celdas[16]
            columna_R = celdas[17]
            columna_S = celdas[18]
            columna_T = celdas[19]
            columna_U = celdas[20]
            columna_V = celdas[21]

            if columna_B != '':
                nop = columna_B
                protocolo = columna_V
                imprimir_comanda_desde_string(columna_U)
                datos = convertir_string_a_dicc(columna_U)

                status = columna_T
                adonde = columna_R
                comentario_op = columna_P
                comentario_grupo = columna_Q

                if protocolo == '101' and adonde != '':
                    print(f"Procesando aprobacion de : {datos['operador']}")
                    procesar_aprobacion(datos, adonde, comentario_op, comentario_grupo)
                    enviar_notificacion_resolucion_cc("101", datos, contenido_col_L=columna_L, comentario_cc=columna_Q)
                    modificar_spreadsheet_aprobaciones(f"S{numero_registro}", [0])
                    modificar_spreadsheet_aprobaciones(f"T{numero_registro}", ["APROBADO"])
                elif protocolo == '102':
                    #procesar_desaprobacion(datos, comentario_op)
                    enviar_notificacion_resolucion_cc("102", datos, contenido_col_L=columna_L, comentario_cc=columna_Q)
                    modificar_spreadsheet_aprobaciones(f"S{numero_registro}", [0])
                    modificar_spreadsheet_aprobaciones(f"T{numero_registro}", ["DESAPROBADO"])
                elif protocolo == '103':
                    procesar_cancelacion(datos, adonde, comentario_op, comentario_grupo)
                    enviar_notificacion_resolucion_cc("103", datos, contenido_col_L=columna_L, comentario_cc=columna_Q)
                    modificar_spreadsheet_aprobaciones(f"S{numero_registro}", [0])
                    modificar_spreadsheet_aprobaciones(f"T{numero_registro}", ["CANCELADO"])

            numero_registro += 1

        print("------------------------------")
        print("\nCiclo " + str(n) + " de aprobaciones cerrado.\n")
    except Exception as e:
        print(f"[jaime_aprobaciones] Error en ciclo: {e}")
        notificar_error_a_monitoreo(e, "jaime_aprobaciones")
    time.sleep(15)