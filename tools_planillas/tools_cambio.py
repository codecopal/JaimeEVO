from google.oauth2.service_account import Credentials
import gspread
import asyncio
from datetime import datetime

from staging_routes.planillas_routes import SCOPES,SERVICE_ACCOUNT_JAIME_CAMBIO,SAMPLE_SPREADSHEET_ID_CAMBIO

################################ CAMBIO TOOLS ####################################

def conectar_sheet_cambio():
    #Connect with GS Spreadsheet
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_CAMBIO,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    sheet_cambio = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_CAMBIO)
    
    return sheet_cambio

sheet_compra_y_venta_rojo = conectar_sheet_cambio()


def cargar_op_cambio_planilla(cliente, operacion,sheet_compra_y_venta_rojo=sheet_compra_y_venta_rojo):
    # Definir variables a partir de los parámetros
    detalles = operacion['detalles']
    header = f"* Operador: {cliente}\n* Cuenta Cliente: {cliente}\n\n"
    
    # En base a la operación
    if detalles['tipo'] == 'COMPRA':
        TIPO_DE_OPERACION = 1
        IMPORTE = detalles['importe']
        TIPO_CAMBIO = detalles['cotizacion']
        print("-----------------------------------------------\n",detalles.get('comisionista'),"\n-----------------------------------------------\n")
        COMISIONISTA = 'SI' if detalles.get('comisionista') == 'on' else 'NO'
        MONEDA_EXTRANJERA = detalles['monedaA']
        
        if COMISIONISTA == 'SI':
            NOMBRE_DE_CORREDOR = detalles.get('clienteComisionista', "-")
            NUMERO_DE_CORREDOR = ""
            COMISION_DE_CORREDOR = detalles.get('cotizacionComisionista', "-")
        else:
            NOMBRE_DE_CORREDOR = "-"
            NUMERO_DE_CORREDOR = "-"
            COMISION_DE_CORREDOR = "-"
            
        OBSERVACIONES = detalles.get('observacion', "")
        BODY = header + f"Compra de {IMPORTE} {MONEDA_EXTRANJERA}\n" + OBSERVACIONES

    elif detalles['tipo'] == 'VENTA':
        TIPO_DE_OPERACION = 2
        IMPORTE = detalles['importe']
        TIPO_CAMBIO = detalles['cotizacion']
        COMISIONISTA = 'SI' if detalles.get('comisionista') == 'on' else 'NO'
        MONEDA_EXTRANJERA = detalles['monedaA']
        
        if COMISIONISTA == 'SI':
            NOMBRE_DE_CORREDOR = detalles.get('clienteComisionista', "-")
            NUMERO_DE_CORREDOR = ""
            COMISION_DE_CORREDOR = detalles.get('cotizacionComisionista', "-")
        else:
            NOMBRE_DE_CORREDOR = "-"
            NUMERO_DE_CORREDOR = "-"
            COMISION_DE_CORREDOR = "-"
            
        OBSERVACIONES = detalles.get('observacion', "")
        BODY = header + f"Venta de {IMPORTE} {MONEDA_EXTRANJERA}\n" + OBSERVACIONES

    # Asignar los campos fijos
    CLIENTE = ""
    NOMBRE_DE_CLIENTE = cliente
    TIPO_DE_INSTRUMENTO = 1
    PARA_CARGAR = 0
    STATUS = "-"

    # Seleccionar la hoja correspondiente según la moneda extranjera
    if MONEDA_EXTRANJERA == 'USD':
        page_compra_y_venta = sheet_compra_y_venta_rojo.worksheet("REGISTROS CAMBIO")
    else:
        page_compra_y_venta = sheet_compra_y_venta_rojo.worksheet("ARBITRAJES")
    
    registro_operaciones_raw = page_compra_y_venta.get_values("D1")
    registro_operaciones = str(int(registro_operaciones_raw[0][0]) + 4)

    # Actualizar las celdas con la información correspondiente
    page_compra_y_venta.update("A" + registro_operaciones + ":C" + registro_operaciones,
    [[TIPO_DE_OPERACION, CLIENTE, NOMBRE_DE_CLIENTE]])

    page_compra_y_venta.update("E" + registro_operaciones + ":K" + registro_operaciones,
    [[TIPO_DE_INSTRUMENTO, MONEDA_EXTRANJERA, IMPORTE, TIPO_CAMBIO, COMISIONISTA, NUMERO_DE_CORREDOR, NOMBRE_DE_CORREDOR]])

    page_compra_y_venta.update("M" + registro_operaciones + ":Q" + registro_operaciones,
    [[COMISION_DE_CORREDOR, OBSERVACIONES, PARA_CARGAR, STATUS, BODY]])

    return registro_operaciones
