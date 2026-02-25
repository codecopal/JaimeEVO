from google.oauth2.service_account import Credentials
import gspread
import asyncio
from datetime import datetime

from staging_routes.planillas_routes import SCOPES, BD_ENIAC_2, SAMPLE_SPREADSHEET_ID_BD

def conectar_sheet_db():
    # Conectar con la hoja de cálculo de Google Sheets
    # Usa SAMPLE_SPREADSHEET_ID_BD desde la configuración según el entorno (staging/production)
    creds_db = Credentials.from_service_account_file(BD_ENIAC_2, scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)
    sheet_seguimiento_cruce_entre_clientes = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_BD)
    return sheet_seguimiento_cruce_entre_clientes

def cargar_operacion(sheet_bd,body):#COMENTARIO CC y columna agregado.
    import json
    
    try:
        worksheet_bd = sheet_bd.worksheet("BASE DE DATOS")
        
        numero_registro_raw = worksheet_bd.get_values("F1")
        if not numero_registro_raw or not numero_registro_raw[0] or not numero_registro_raw[0][0]:
            raise ValueError("No se pudo obtener el número de registro desde F1")
        
        numero_registro = str(int(numero_registro_raw[0][0])+2)
        ID = numero_registro    
        FECHA = str(datetime.now())
        
        # Convertir body a JSON string para mejor legibilidad
        body_json = json.dumps(body, indent=2, ensure_ascii=False)
        
        # Actualizar solo las columnas necesarias (A, B, C)
        # A = ID, B = FECHA, C = JSON del body
        rango = f"A{numero_registro}:C{numero_registro}"
        valores = [[ID, FECHA, body_json]]
        
        worksheet_bd.update(rango, valores)
        
        # Obtener nombre de la hoja y planilla
        nombre_hoja = worksheet_bd.title
        nombre_planilla = sheet_bd.title
        
        print(f"Cargado en el registro {ID} de la hoja \"{nombre_hoja}\" de la planilla \"{nombre_planilla}\"")

        return ID
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.exception(f"Error al cargar operación en Google Sheets: {str(e)}")
        raise
