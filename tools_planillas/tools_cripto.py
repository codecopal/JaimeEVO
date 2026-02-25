from google.oauth2.service_account import Credentials
import gspread
import asyncio

from tools.tools_tiempo import get_actual_date,get_actual_time
from staging_routes.planillas_routes import SCOPES,SERVICE_ACCOUNT_JAIME_CRIPTO_UPLOAD,SAMPLE_SPREADSHEET_ID_CRIPTO,SERVICE_ACCOUNT_JAIME_CRIPTO_REVIEW

################################ CRIPTO TOOLS ####################################
# Seguimiento de la carga a SAMPLE_SPREADSHEET_ID_CRIPTO (hoja REGISTROS):
# - Consola API (python api.py): cuando llega una comanda nueva con CRIPTO (a aprobación o directa).
# - Consola jaime_aprobaciones.py: cuando se aprueba una operación CRIPTO en la planilla de aprobaciones.
# En ambas verás el log "[CRIPTO planilla] Cargado en REGISTROS fila ...".

def conectar_sheet_cripto():
    #Connect with GS Spreadsheet
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_CRIPTO_UPLOAD,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    sheet_cripto = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_CRIPTO)
    
    return sheet_cripto

sheet_cripto = conectar_sheet_cripto()

def conectar_sheet_cripto_review():
    #Connect with GS Spreadsheet
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_CRIPTO_REVIEW,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    sheet_cripto = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_CRIPTO)
    
    return sheet_cripto

sheet_cripto_review = conectar_sheet_cripto_review()

def cargar_op_cripto_planilla(operador, cliente, operacion, data_json, necesita_aprobacion=False, sheet_cripto=sheet_cripto):
    """
    Carga la operación CRIPTO en la planilla SAMPLE_SPREADSHEET_ID_CRIPTO, hoja REGISTROS.
    Acepta comanda con operacion['operacion'] y operacion['detalles'] (tipo, importe, monedaA, cantidad, etc.).
    """
    det = operacion.get("detalles") or {}
    tipo_detalles = (det.get("tipo") or "").strip().upper()
    importe = det.get("importe", "")
    monedaA = det.get("monedaA", "")
    cantidad = det.get("cantidad", "")
    monedaB = det.get("monedaB", "")
    observaciones = det.get("observaciones", "") or ""
    wallet = det.get("wallet", "") or ""

    # Cliente puede ser "Nombre - Codigo" o solo "Nombre"
    cliente_str = (cliente or "").strip()
    partes_cliente = cliente_str.split("-", 1)
    NOMBRE_DE_CLIENTE = (partes_cliente[0] or "").strip()
    CODIGO_CLIENTE = (partes_cliente[1] or "").strip() if len(partes_cliente) > 1 else ""

    page_cripto = sheet_cripto.worksheet("REGISTROS")
    try:
        registro_operaciones_raw = page_cripto.get_values("E1")
        ultimo = registro_operaciones_raw[0][0] if registro_operaciones_raw and registro_operaciones_raw[0] else 0
        registro_operaciones = str(int(ultimo) + 8)
    except (TypeError, ValueError, IndexError):
        registro_operaciones = "8"

    if "VENTA" in tipo_detalles:
        FECHA = get_actual_date()
        OPERADOR = operador
        OPERACION = tipo_detalles 
        MONEDA = monedaA
        #INGRESA EN
        MONTO_INGRESA = importe
        CUENTA_INGRESA = ''#vacio
        RECIBIDO = "-"
        #APROBACION
        APROBACION = "APROBADO"
        #SALE DE
        MONTO_SALEDE = cantidad
        ENVIAR = 0
        CARGAR = 0
        STATUS = "ESPERANDO ACCION"
        OBSERVACIONES = observaciones
        #CUENTA_SALEDE = x[] #carga orne
        VACIO = ""
        
        #cargar venta
        page_cripto.update("C" + registro_operaciones + ":O"  + registro_operaciones,
        [[   
            CODIGO_CLIENTE,
            FECHA,
            NOMBRE_DE_CLIENTE,
            OPERADOR,
            OPERACION,
            MONEDA,

            #INGRESA EN
            0,
            MONTO_INGRESA, 	
            "En cuenta",
            
            #APROBACION
            APROBACION,
            
            #SALE DE
            MONTO_SALEDE,
            "(ESCRIBIR WALLET)", #carga orne
            STATUS
            ]])
        
        page_cripto.update("S"+registro_operaciones,[[f"{OBSERVACIONES}"]])

    elif "COMPRA" in tipo_detalles:
        FECHA = get_actual_date()
        OPERADOR = operador
        OPERACION = tipo_detalles
        MONEDA = "USDT"  #SIEMPRE USDT
        #INGRESA EN
        MONTO_INGRESA = cantidad 
        CUENTA_INGRESA = wallet
        CODIGO_CLIENTE_INGRESA = wallet
        RECIBIDO = 0
        
        #APROBACION
        
        if necesita_aprobacion:
            APROBACION = "NOTIFICAR"
        else:
            APROBACION = "NO NECESARIO"
        
        STATUS = "ESPERANDO ACCION"        

        #SALE DE
        MONTO_SALEDE = importe
        #CUENTA_SALEDE = x[] #carga orne
        OBSERVACIONES = observaciones
        VACIO = ""
        ENVIAR = 0
        CARGAR = 0
        
        #cargar compra
        page_cripto.update("C" + registro_operaciones + ":O"  + registro_operaciones,
        [[   
            CODIGO_CLIENTE,#2
            FECHA,#3
            NOMBRE_DE_CLIENTE,#4
            OPERADOR,#5
            OPERACION,#6
            MONEDA,#7
            
            #INGRESA EN
            RECIBIDO,#8
            MONTO_INGRESA,#9 	
            CUENTA_INGRESA,#10

            #APROBACION
            APROBACION,#11
            
            #SALE DE
            MONTO_SALEDE,#12
            "En Cuenta", #13 #carga orne
            STATUS #14
            ]])


        page_cripto.update("S"+registro_operaciones,[[OBSERVACIONES]])

    else:
        # Tipo no reconocido (ej. vacío o distinto de COMPRA/VENTA): solo guardar comanda en X para trazabilidad
        import logging
        logging.getLogger(__name__).warning(
            "CRIPTO con tipo_detalles=%r no es COMPRA ni VENTA; se guarda solo data_json en columna X",
            tipo_detalles,
        )

    # Siempre registrar la comanda completa en columna X
    page_cripto.update("X" + registro_operaciones, [[str(data_json)]])

    # Seguimiento: este mensaje aparece en la consola que ejecutó la carga (API o jaime_aprobaciones)
    print(f"[CRIPTO planilla] Cargado en REGISTROS fila {registro_operaciones} | {operador} | {cliente_str} | {tipo_detalles}")

    return "C" + registro_operaciones

