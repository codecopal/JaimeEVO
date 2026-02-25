from google.oauth2.service_account import Credentials
import gspread
import re
from datetime import datetime

# Importaciones locales
from tools.tools_datos import sacar_monedas, sacar_numeros_aprobacion, convertir_string_a_dicc
from tools.tools_tiempo import get_actual_date
from staging_routes.planillas_routes import SCOPES, SERVICE_ACCOUNT_JAIME_COMEX, SAMPLE_SPREADSHEET_ID_COMEX
from staging_routes.vars import terminologia_destino

# Constantes
HOJA_COMEX = {
    "ENVIO_INTERNACIONAL_OP": "TTs Pendientes IA",
    "RECIBO_INTERNACIONAL_OP": "TTs Pendientes IA",
    "ENVIO + UNICORN": "Cruces Pendientes IA",
    "RECIBO_INTERNACIONAL_UNICORN_OP": "Cruces Pendientes IA",
}
HOJA_CRIPTO_APROBADOS = "CRIPTO Aprobados"  # Hoja en el mismo spreadsheet COMEX para operaciones CRIPTO aprobadas
ESPACIO_VACIO = ""

# Conexión con Google Sheets
def conectar_sheet_comex():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_COMEX, scopes=SCOPES)
    return gspread.authorize(creds).open_by_key(SAMPLE_SPREADSHEET_ID_COMEX)

sheet_comex = conectar_sheet_comex()

# Función principal para cargar operaciones
def cargar_operacion_comex_planilla(operador,cuenta_cliente,operacion,data_json,sheet_comex=sheet_comex):
    print(f"la cuenta cliente de comex es:{cuenta_cliente}")
    print(operacion)
    # Datos comunes
    OPERADOR = operador
    FECHA = get_actual_date()
    OBSERVACIONES = operacion["detalles"]["observaciones"]
    TIPO_OPERACION = operacion["detalles"]["tipoOperacion"] 
    MONTO_REAL = ""
    MONTO = operacion["detalles"]["importe"]
    FECHA_CONFIRMACION = "(LLENAR FECHA COMPROBANTE)"
    MONEDA = operacion["detalles"]["moneda"]
    ORDENANTE_BENEFICIARIO = operacion["detalles"]["ordenante"] if TIPO_OPERACION == "RECIBO" else operacion["detalles"]["beneficiario"]
    
    # Asignar las comisiones según el flujo
    if TIPO_OPERACION == "RECIBO":
        ENVIA = cuenta_cliente
        RECIBE = "(A DEFINIR)" if operacion["detalles"]["origenFondos"] != "UNICORN" else "UNICORN CAKE"
        ENVIA_COBRAMOS_PORCENTAJE = operacion["detalles"]["comision"].replace("porcentaje","").strip() if "porcentaje" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "COBRAMOS" else ""
        ENVIA_COBRAMOS_FIJO = operacion["detalles"]["comision"].replace("nominal","").strip() if "nominal" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "COBRAMOS" else ""
        ENVIA_PAGAMOS_PORCENTAJE = operacion["detalles"]["comision"].replace("porcentaje","").strip() if "porcentaje" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "PAGAMOS" else ""
        ENVIA_PAGAMOS_FIJO = operacion["detalles"]["comision"].replace("nominal","").strip() if "NOMINAL" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "PAGAMOS" else ""
        RECIBE_COBRAMOS_PORCENTAJE = ""
        RECIBE_COBRAMOS_FIJO = ""
        RECIBE_PAGAMOS_PORCENTAJE = ""
        RECIBE_PAGAMOS_FIJO = ""
    else:
        ENVIA = "(A DEFINIR)" if operacion["detalles"]["origenFondos"] != "UNICORN" else "UNICORN CAKE"
        RECIBE = cuenta_cliente
        ENVIA_COBRAMOS_PORCENTAJE = ""
        ENVIA_COBRAMOS_FIJO = ""
        ENVIA_PAGAMOS_PORCENTAJE = ""
        ENVIA_PAGAMOS_FIJO = ""
        RECIBE_COBRAMOS_PORCENTAJE = operacion["detalles"]["comision"].replace("porcentaje","").strip() if "porcentaje" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "COBRAMOS" else ""
        RECIBE_COBRAMOS_FIJO = operacion["detalles"]["comision"].replace("nominal","").strip() if "nominal" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "COBRAMOS" else ""
        RECIBE_PAGAMOS_PORCENTAJE = operacion["detalles"]["comision"].replace("porcentaje","").strip() if "porcentaje" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "PAGAMOS" else ""
        RECIBE_PAGAMOS_FIJO = operacion["detalles"]["comision"].replace("nominal","").strip() if "nominal" in operacion["detalles"]["comision"] and operacion["detalles"]["cobramosPagamos"] == "PAGAMOS" else ""

    COLUMNA_VERIFICACION = False

    worksheet = sheet_comex.worksheet("Cruces Pendientes IA" if operacion["detalles"]["origenFondos"] == "UNICORN" else "TTs Pendientes IA")
    
    numero_registro = int(worksheet.get_values("D2")[0][0]) + 5
       
    worksheet.update("E" + str(numero_registro)+ ":AC" +  str(numero_registro) ,   
    [[
        OPERADOR,
        FECHA,
        OBSERVACIONES,
        TIPO_OPERACION,
        MONTO_REAL,
        MONTO,
        FECHA_CONFIRMACION,
        MONEDA,
        ENVIA,
        ENVIA_COBRAMOS_PORCENTAJE,
        ESPACIO_VACIO,
        ENVIA_COBRAMOS_FIJO,
        ENVIA_PAGAMOS_PORCENTAJE,
        ESPACIO_VACIO,
        ENVIA_PAGAMOS_FIJO,
        RECIBE,
        RECIBE_COBRAMOS_PORCENTAJE,
        ESPACIO_VACIO,
        RECIBE_COBRAMOS_FIJO,
        RECIBE_PAGAMOS_PORCENTAJE,
        ESPACIO_VACIO,
        RECIBE_PAGAMOS_FIJO,
        COLUMNA_VERIFICACION,
        ORDENANTE_BENEFICIARIO,
        str(data_json)
    ]])

# Cargar operación CRIPTO aprobada en la planilla COMEX (mismo spreadsheet, hoja "CRIPTO Aprobados")
def cargar_operacion_cripto_comex_planilla(operador, cuenta_cliente, operacion, data_json, sheet_comex=sheet_comex):
    """
    Escribe en SAMPLE_SPREADSHEET_ID_COMEX una fila con la operación CRIPTO ya aprobada.
    Usa la hoja HOJA_CRIPTO_APROBADOS (crear en el spreadsheet COMEX si no existe).
    """
    det = operacion.get("detalles", {})
    FECHA = get_actual_date()
    TIPO = det.get("tipo", "N/A")  # COMPRA o VENTA
    IMPORTE = det.get("importe", "")
    MONEDA_A = det.get("monedaA", "")
    CANTIDAD = det.get("cantidad", "")
    MONEDA_B = det.get("monedaB", "")
    OBSERVACIONES = det.get("observaciones", "")
    try:
        worksheet = sheet_comex.worksheet(HOJA_CRIPTO_APROBADOS)
    except gspread.WorksheetNotFound:
        worksheet = sheet_comex.add_worksheet(title=HOJA_CRIPTO_APROBADOS, rows=500, cols=12)
        worksheet.append_row(["Operador", "Fecha", "Cliente", "Tipo", "Importe", "Moneda", "Cantidad", "MonedaB", "Observaciones", "data_json"])
    row = [operador, FECHA, cuenta_cliente, TIPO, IMPORTE, MONEDA_A, CANTIDAD, MONEDA_B, OBSERVACIONES, str(data_json)]
    worksheet.append_row(row)
    print(f"[COMEX] CRIPTO aprobado cargado en hoja '{HOJA_CRIPTO_APROBADOS}' - {operador} / {cuenta_cliente} / {TIPO}")

# Interpretar texto de la comisión
def interpretar_comision(texto_comision):
    try:
        # Intentar evaluar la comisión como una lista
        return eval(texto_comision) if isinstance(eval(texto_comision), list) else ["", "", "", ""]
    except:
        # Devolver valores vacíos si ocurre un error
        return ["", "", "", ""]

# Normalizar el destino a un nombre estándar
def normalizar_destino(destino):
    for nombre_estandarizado, variantes in terminologia_destino.items():
        if destino in variantes:
            return nombre_estandarizado
    return destino
