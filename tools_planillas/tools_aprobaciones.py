# Variables de rutas para subir todo 
from staging_routes.planillas_routes import SCOPES,SERVICE_ACCOUNT_JAIME_APROBACIONES_REVIEW,SERVICE_ACCOUNT_JAIME_APROBACIONES_UPLOAD,SAMPLE_SPREADSHEET_ID_APROBACIONES
from staging_routes.vars import *
#Herramientas para la conexion con planillas de google
from google.oauth2.service_account import Credentials
import gspread

#Herramientas grals
from tools.tools_tiempo import get_actual_date,get_actual_time
from tools.tools_resumenes import generar_resumen
import time
import ast
import re

def conectar_sheet_aprobaciones():
    #Connect with GS Spreadsheet
    print(f"[conectar_sheet_aprobaciones] Conectando a Google Sheet ID: {SAMPLE_SPREADSHEET_ID_APROBACIONES}")
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_APROBACIONES_UPLOAD,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    sheet_aprobaciones = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_APROBACIONES)
    print(f"[conectar_sheet_aprobaciones] Conexión exitosa a Sheet ID: {SAMPLE_SPREADSHEET_ID_APROBACIONES}")
    
    return sheet_aprobaciones

print(f"[tools_aprobaciones] Inicializando conexión a Google Sheet...")
sheet_aprobaciones = conectar_sheet_aprobaciones()
print(f"[tools_aprobaciones] Google Sheet ID configurado: {SAMPLE_SPREADSHEET_ID_APROBACIONES}")


def sistema_cliente(data_json: dict) -> str:
    """
    Retorna 'FONDO' si el campo 'cliente' contiene la palabra completa 'AZUL'
    (sin importar mayúsculas/minúsculas). En caso contrario, 'COPAL'.
    Si falta 'cliente', devuelve 'COPAL'.
    """
    cliente = str(data_json.get("cliente", ""))
    # palabra completa 'AZUL' (no matchea 'azulejo', por ejemplo)
    if re.search(r"\bAZUL\b", cliente, flags=re.IGNORECASE):
        return "FONDO"
    return "COPAL"


def subir_operacion_planilla_aprobaciones(operador,cuenta_cliente,data_json,sheet_aprobaciones=sheet_aprobaciones):
    
    print(f"[subir_operacion_planilla_aprobaciones] Usando Google Sheet ID: {SAMPLE_SPREADSHEET_ID_APROBACIONES}")
    ID = "-"
    HORARIO = get_actual_time() + " - " + get_actual_date()  
    CUANTO_COBRO = "-"
    COMO_COBRO = "-"
    SISTEMA = sistema_cliente(data_json)
    CUANTO_PAGO = "-"
    COMO_PAGO = "-" 
    COMANDAS = generar_resumen(operador,cuenta_cliente,data_json)

    page_aprobaciones = sheet_aprobaciones.worksheet("PLANILLA CENTRAL CREDITOS") 
    registro_operaciones_raw = page_aprobaciones.get_values("F1")
    
    registro_operaciones = str(int(registro_operaciones_raw[0][0]) + 5)
    
    page_aprobaciones.update("A" + registro_operaciones + ":F"  + registro_operaciones,
    [[   
        "!", 
        ID,#NUMERO DE OPERACION
        HORARIO,#HORARIO
        operador.upper(), #OPERADOR
        cuenta_cliente.upper(), #CUENTA CLIENTE
        SISTEMA
       
    ]])
    #asi estaba antess
    # page_aprobaciones.update("A" + registro_operaciones + ":J"  + registro_operaciones,
    # [[   
    #     "!", 
    #     ID,#NUMERO DE OPERACION
    #     HORARIO,#HORARIO
    #     operador.upper(), #OPERADOR
    #     cuenta_cliente.upper(), #CUENTA CLIENTE
    #     CUANTO_COBRO, #CUANTO COBRO
    #     COMO_COBRO,#COMO COBRO
    #     'STATUS INDETERMINADO', #STATUS DEL COBRO
    #     CUANTO_PAGO, #CUANTO PAGO
    #     COMO_PAGO,  #COMO PAGO
    # ]])
    
    page_aprobaciones.update("L" + registro_operaciones,[[COMANDAS]])
    
    hay_operacion_compra_cripto = any(x["operacion"] == "COMPRA CRIPTO" for x in data_json["comanda"]) 
    
    if hay_operacion_compra_cripto == True:  
        page_aprobaciones.update("T" + registro_operaciones + ":U"  + registro_operaciones,[[
            "ESPERANDO COBRO",
            str(data_json) #ESPERANDO COBRO, ESPERANDO ACCION, DESAPROBADO, CANCELADO, APROBADO,INSTRUCCION INVALIDA
        ]]) 
    else:
        page_aprobaciones.update("T" + registro_operaciones + ":U"  + registro_operaciones,[[
            "ESPERANDO ACCION",
            str(data_json) #ESPERANDO COBRO, ESPERANDO ACCION, DESAPROBADO, CANCELADO, APROBADO,INSTRUCCION INVALIDA
        ]]) 

    
    return registro_operaciones

def obtener_db_aprobaciones(sheet_aprobaciones=sheet_aprobaciones):
    print(f"[obtener_db_aprobaciones] Obteniendo datos de Google Sheet ID: {SAMPLE_SPREADSHEET_ID_APROBACIONES}")
    page_aprobaciones = sheet_aprobaciones.worksheet("PLANILLA CENTRAL CREDITOS")   
    for i in range(5):
        try:
            # Simulamos la conexión con Google Sheets
            db = page_aprobaciones.get_values("A5:$V") #! cambio de "V300" a "$V"
            break  # Salimos del for
        except gspread.exceptions.APIError as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
    
    return db

def modificar_spreadsheet_aprobaciones(range,value,sheet_aprobaciones=sheet_aprobaciones):
    print(f"[modificar_spreadsheet_aprobaciones] Modificando Google Sheet ID: {SAMPLE_SPREADSHEET_ID_APROBACIONES} - Rango: {range}")
    page_aprobaciones = sheet_aprobaciones.worksheet("PLANILLA CENTRAL CREDITOS")
    page_aprobaciones.update(range,[value])


def enviar_notificacion_resolucion_cc(
    protocolo: str,
    datos: dict,
    contenido_col_L: str = "",
    comentario_cc: str = "",
) -> None:
    """
    Envía al grupo NOTIFICACIONES CC un mensaje con el resultado de la resolución
    (aprobado / desaprobado / cancelado), datos de la columna L y comentario CC (columna Q).
    No hace nada si NOTIFICACIONES_CC_GROUP_ID no está configurado en .env.
    """
    from staging_routes.tgrm_routes import bot, notificaciones_cc_group_id

    chat_id = (notificaciones_cc_group_id or "").strip()
    if not chat_id:
        return

    operador = datos.get("operador", "")
    cliente = datos.get("cliente", "")

    if protocolo == "101":
        icono = check
        estado = "APROBADO"
    elif protocolo == "102":
        icono = uncheck
        estado = "DESAPROBADO"
    elif protocolo == "103":
        icono = uncheck
        estado = "CANCELADO"
    else:
        return

    mensaje = (
        f"{icono} {estado}\n"
        f"Operador: {operador} | Cliente: {cliente}\n\n"
        f"{contenido_col_L or '-'}\n\n"
        f"COMENTARIO CC: {comentario_cc or '-'}"
    )

    try:
        bot.send_message(chat_id, mensaje)
    except Exception as e:
        print(f"[enviar_notificacion_resolucion_cc] Error al enviar mensaje a {chat_id}: {e}")
        from tools.tools_monitoreo import notificar_error_a_monitoreo
        notificar_error_a_monitoreo(e, "enviar_notificacion_resolucion_cc")


def modificar_compra_id_aprobaciones(celda,sheet_aprobaciones=sheet_aprobaciones):
    print(f"[modificar_compra_id_aprobaciones] Modificando Google Sheet ID: {SAMPLE_SPREADSHEET_ID_APROBACIONES} - Celda: {celda}")
    page_aprobaciones = sheet_aprobaciones.worksheet("PLANILLA CENTRAL CREDITOS")
    text = page_aprobaciones.get_values(celda)
    page_aprobaciones.update(celda,[[text.replace(uncheck,check)]])


def imprimir_comanda_bonita(data, nivel=0):
    sangria = "  " * nivel  # Dos espacios por nivel
    resultado = ""

    if isinstance(data, dict):
        for clave, valor in data.items():
            if isinstance(valor, (dict, list)):
                linea = f"{sangria}📂 {clave.upper()}:\n"
                print(linea, end="")
                resultado += linea
                resultado += imprimir_comanda_bonita(valor, nivel + 1)
            else:
                linea = f"{sangria}- {clave.title()}: {valor}\n"
                print(linea, end="")
                resultado += linea

    elif isinstance(data, list):
        for i, item in enumerate(data, 1):
            linea = f"\n{'-' * 35} \n {sangria}🔸 Operación {i}:\n"
            print(linea, end="")
            resultado += linea
            resultado += imprimir_comanda_bonita(item, nivel + 1)

    else:
        linea = f"{sangria}{data}\n"
        print(linea, end="")
        resultado += linea

    return resultado


def imprimir_comanda_desde_string(cadena_comanda):
    """
    Recibe un string que representa un dict (comanda) y lo imprime en formato bonito usando imprimir_comanda_bonita().
    """
    try:
        comanda = ast.literal_eval(cadena_comanda)
    except Exception as e:
        print(f"❌ Error al interpretar la cadena: {e}")
        return
    comanda = f"\n📋 COMANDA \n{'-' * 40}"
    comanda += imprimir_comanda_bonita(comanda)
    comanda +=f"{'-' * 40} \n"
    print("\n📋 COMANDA \n" + "-" * 40)
    imprimir_comanda_bonita(comanda)
    print("-" * 40 + "\n")
