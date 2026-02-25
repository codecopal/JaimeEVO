# Herramientas de librerias generales
from google.oauth2.service_account import Credentials
import gspread
import asyncio
import time

from tools.tools_tiempo import get_actual_date,get_actual_time
from staging_routes.planillas_routes import SCOPES,SERVICE_ACCOUNT_JAIME_LOGISTICAS_UPLOAD,SAMPLE_SPREADSHEET_ID_LOGISTICAS


def conectar_sheet_logistica():
    #Connect with GS Spreadsheet
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_LOGISTICAS_UPLOAD,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    sheet_cambio = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_LOGISTICAS)
    
    return sheet_cambio

sheet_logistica = conectar_sheet_logistica()

def cargar_op_logistica_planilla(operador,cliente,operacion,data_json,sheet_logistica=sheet_logistica):
    # Definir variables a partir de los parámetros
    header = f"* Operador: {cliente}\n* Cuenta Cliente: {cliente}\n\n"
    
    # Extraer los detalles del diccionario
    tipo_operacion = operacion.get('operacion', 'No especificado')
        
    direccion = operacion['detalles'].get('direccion', 'No especificado')
    franjaHorario = operacion['detalles'].get('franjaHoraria', 'No especificado')
    
    deParteDe = operacion['detalles'].get('deParteDe', 'No especificado')
    preguntarPor = operacion['detalles'].get('preguntarPor', 'No especificado') # comision cliente
    tieneCochera = operacion['detalles'].get('tieneCochera', 'No especificado')
    
    importes = operacion['detalles']['importes']    

    observaciones = operacion['detalles'].get('observaciones', 'NO')

    #ES SIEMPRE EL ID DEL MENSAJE DE APROBACION
    page_logistica = sheet_logistica.worksheet("OPERACIONES: LOGISTICA")
    registro_operaciones_raw = page_logistica.get_values("E1")
    registro_operaciones = str(int(registro_operaciones_raw[0][0]) + 5)

    
    HORARIO = franjaHorario
    DE_PARTE_QUIEN = deParteDe    
    POR_QUIEN_PREGUNTAMOS = preguntarPor
    TIENE_COCHERA = tieneCochera

    page_logistica.update("B" + registro_operaciones + ":O"  + registro_operaciones,
    [[   
        data_json["ID"], 
        get_actual_time(),
        operador,
        cliente,
        " + ".join([f"{item['importe']} {item['moneda']}" for item in importes if item["tipoOperacion"] == "BUSCAMOS"]),
        " + ".join([f"{item['importe']} {item['moneda']}" for item in importes if item["tipoOperacion"] == "PAGAMOS"]),
        direccion,
        "-", 
        "LOGISTICA",
        observaciones,
        HORARIO,
        DE_PARTE_QUIEN,
        POR_QUIEN_PREGUNTAMOS,
        TIENE_COCHERA
    ]])
    
    page_logistica.update("Z" + registro_operaciones + ":AA"  + registro_operaciones,[[
            "ESPERANDO ACCION",
            str(data_json) #ESPERANDO COBRO, ESPERANDO ACCION, DESAPROBADO, CANCELADO, APROBADO,INSTRUCCION INVALIDA
        ]])
    
    print(f"::::::::::::::::::::::::::::\n::::::::::::::::::::::::::::\nse cargó en {registro_operaciones_raw}\n ::::::::::::::::::::::::::::\n::::::::::::::::::::::::::::\n::::::::::::::::::::::::::::\n ")


def obtener_logistica_db():
    page_logistica = sheet_logistica.worksheet("OPERACIONES: LOGISTICA")
    for i in range(5):
        try:
            # Simulamos la conexión con Google Sheets
            logistica = page_logistica.get_values("B5:$AB")        
            break  # Salimos del for
        except gspread.exceptions.APIError as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
        except Exception as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
    
    return logistica

def modificar_spreadsheet_logistica(range,value, sheet_logistica=sheet_logistica):
    page_logistica = sheet_logistica.worksheet("OPERACIONES: LOGISTICA")
    page_logistica.update(range,[value])
    