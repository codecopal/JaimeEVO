# Variables de rutas para subir todo 
from staging_routes.planillas_routes import SCOPES,SERVICE_ACCOUNT_JAIME_PEDIDOPROVEEDORES_UPLOAD,SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES,SERVICE_ACCOUNT_JAIME_PROVEEDORES_CABLES,SERVICE_ACCOUNT_JAIME_PROVEEDORES_EFECTIVO

#Herramientas para la conexion con planillas de google
from google.oauth2.service_account import Credentials
import gspread

#Herramientas grals
from tools.tools_tiempo import get_actual_date,get_actual_time
from tools.tools_resumenes import generar_resumen
import time

def conectar_sheet_proveedores():
    """
    Conecta con una hoja de cálculo de Google Sheets utilizando credenciales específicas.
    """
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_PEDIDOPROVEEDORES_UPLOAD, scopes=SCOPES)
    agc = gspread.authorize(creds)
    return agc.open_by_key(SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES)

sheet_proveedores = conectar_sheet_proveedores()

def cargar_operacion_proveedores_planilla(worksheet_name, data, rango, observacion_grupo, id_prefix,sheet_proveedores=sheet_proveedores):
    """
    Carga datos genéricos a una hoja específica de Google Sheets.
    """

    valores_hoja = sheet_proveedores.worksheet(worksheet_name)
    numero_registro_raw = valores_hoja.get_values("G1")
    numero = int(numero_registro_raw[0][0]) + 4
    registro_operaciones = str(numero)
    ID = f"{id_prefix}{registro_operaciones}"

    if worksheet_name == "CRUCE ENTRE CLIENTES":
        valores_hoja.update(f"A{registro_operaciones}:{rango}{registro_operaciones}", [
        [
            data.get("FECHA", get_actual_date()),
            data.get("OPERADOR", ""),
            data.get("OPERACION", ""),
            data.get("OPERACION", ""),
            data.get("IMPORTE", ""),
            data.get("PROVEEDOR", ""),
            "",
            data.get("COMISION_PROVEEDOR", "-"),
            data.get("CLIENTE", ""),
            "",
            data.get("COMISION_CLIENTE", "-"),
            data.get("OBSERVACIONES", ""),
            observacion_grupo,
            ID
        ]
    ])
        valores_hoja.update(f"S{registro_operaciones}", [[str(data.get("BODY", {}))]])
        valores_hoja.update(f"U{registro_operaciones}", [["ESPERANDO ACCION"]])
        
    elif worksheet_name == "PROVEEDOR DEPOSITA EFECTIVO":
    
        valores_hoja.update(f"A{registro_operaciones}:{rango}{registro_operaciones}", [
            [
                data.get("FECHA", get_actual_date()),
                data.get("OPERADOR", ""),
                data.get("CLIENTE", ""),
                data.get("OPERACION", ""),
                data.get("IMPORTE", ""),
                data.get("PROVEEDOR", ""),
                data.get("COMISION_PROVEEDOR", "-"),
                data.get("COMISION_CLIENTE", "-"),
                "",
                "",
                data.get("OBSERVACIONES", ""),
                observacion_grupo,
                ID
            ]
        ])

        valores_hoja.update(f"R{registro_operaciones}", [[str(data.get("BODY", {}))]])
        valores_hoja.update(f"T{registro_operaciones}", [["ESPERANDO ACCION"]])
    
    elif worksheet_name == "EFECTIVO":
    
        valores_hoja.update(f"A{registro_operaciones}:{rango}{registro_operaciones}", [
            [
                data.get("FECHA", get_actual_date()),
                data.get("OPERADOR", ""),
                data.get("CLIENTE", ""),
                data.get("OPERACION", ""),
                data.get("PROVEEDOR", ""),
                data.get("IMPORTE", ""),
                data.get("COMISION_PROVEEDOR", "-"),
                data.get("COMISION_CLIENTE", "-"),
                data.get("QUIEN_VA", "-"),
                data.get("TURNO", "-"),
                data.get("OBSERVACIONES", ""),
                observacion_grupo,
                ID
            ]
        ])

        valores_hoja.update(f"R{registro_operaciones}", [[str(data.get("BODY", {}))]])
        valores_hoja.update(f"T{registro_operaciones}", [["ESPERANDO ACCION"]])
    
    elif worksheet_name == "ENVIO X PROVEEDOR":
    
        valores_hoja.update(f"A{registro_operaciones}:{rango}{registro_operaciones}", [
            [
                data.get("FECHA", get_actual_date()),
                data.get("OPERADOR", ""),
                data.get("CLIENTE", ""),
                worksheet_name,
                data.get("IMPORTE", ""),
                data.get("PROVEEDOR", ""),
                data.get("COMISION_PROVEEDOR", "-"),
                data.get("COMISION_CLIENTE", "-"),
                "-",
                "-",
                "-",
                "-",
                data.get("OBSERVACIONES", "-"),
                observacion_grupo,
                ID
            ]
        ])

        valores_hoja.update(f"T{registro_operaciones}", [[str(data.get("BODY", {}))]])
        valores_hoja.update(f"V{registro_operaciones}", [["ESPERANDO ACCION"]])

    elif worksheet_name == "RECIBO X PROVEEDOR":
    
        valores_hoja.update(f"A{registro_operaciones}:{rango}{registro_operaciones}", [
            [
                data.get("FECHA", get_actual_date()),
                data.get("OPERADOR", ""),
                data.get("CLIENTE", ""),
                worksheet_name,
                data.get("IMPORTE", ""),
                data.get("PROVEEDOR", ""),
                data.get("COMISION_PROVEEDOR", "-"),
                data.get("COMISION_CLIENTE", "-"),
                "-",
                "-",
                "-",
                data.get("OBSERVACIONES", "-"),
                observacion_grupo,
                ID
            ]
        ])

        valores_hoja.update(f"S{registro_operaciones}", [[str(data.get("BODY", {}))]])
        valores_hoja.update(f"U{registro_operaciones}", [["ESPERANDO ACCION"]])
    
        
    return ID

def procesar_datos_y_cargar_proveedores(operador,cuenta_cliente,operacion,data_json, tipo_operacion, observacion_grupo,sheet=sheet_proveedores):
    """
    Procesa los datos según el tipo de operación y los carga en la hoja correspondiente.
    """
    print(f"procesando operacion {tipo_operacion}")

    mapeo_hojas = {
        "PP - EFECTIVO": ("EFECTIVO", "M", "EFE"),
        "PP - CRUCE ENTRE CLIENTES":("CRUCE ENTRE CLIENTES", "N", "CEC"),
        "PP - DEPOSITO BANCARIO": ("PROVEEDOR DEPOSITA EFECTIVO", "M", "PDE"),
    }

    if tipo_operacion == "PP - TRANSFERENCIA":
        if operacion["detalles"]["tipoOperacion"] == "RECIBO": worksheet_name, rango, id_prefix = ("RECIBO X PROVEEDOR", "N", "RPP") 
        if operacion["detalles"]["tipoOperacion"] == "ENVIO": worksheet_name, rango, id_prefix = ("ENVIO X PROVEEDOR", "O", "EPP")
    elif tipo_operacion == "PP - CRUCE ENTRE CLIENTES":
        worksheet_name, rango, id_prefix = ("CRUCE ENTRE CLIENTES", "N", "CEC")
    else:
        worksheet_name, rango, id_prefix = mapeo_hojas.get(tipo_operacion, (None, None, None))
    
    if not worksheet_name:
        print(f"Operación {tipo_operacion} no soportada.")
        return None

    if tipo_operacion == "PP - CRUCE ENTRE CLIENTES":
        data = {
            "FECHA": get_actual_date(),
            "OPERADOR": operador,
            "CLIENTE": operacion["detalles"]["acredita"],
            "OPERACION": operacion["operacion"],
            "PROVEEDOR": operacion["detalles"]["debita"],
            "IMPORTE": f"{operacion["detalles"]["importe"]} {operacion["detalles"]["moneda"]}",
            "COMISION_PROVEEDOR": f"{operacion["detalles"]["tipoDebita"]} {operacion["detalles"]["comisionB"]} {operacion["detalles"]["moneda"]}",
            "COMISION_CLIENTE": f"{operacion["detalles"]["tipoAcredita"]} {operacion["detalles"]["comisionA"]} {operacion["detalles"]["moneda"]}",
            "OBSERVACIONES": operacion["detalles"].get("observaciones", "-"),
            "BODY": str(data_json)
        }
    else:
        data = {
            "FECHA": get_actual_date(),
            "OPERADOR": operador,
            "CLIENTE": cuenta_cliente,
            "OPERACION": operacion["operacion"],
            "PROVEEDOR": operacion["detalles"]["proveedor"],
            "IMPORTE": f"{operacion["detalles"]["importe"]} {operacion["detalles"]["moneda"]}" ,
            "COMISION_PROVEEDOR": f"{operacion["detalles"]["condicionProveedor"]} {operacion["detalles"]["importeProveedor"]} {operacion["detalles"]["monedaProveedor"]}",
            "COMISION_CLIENTE": f"{operacion["detalles"]["condicionCliente"]} {operacion["detalles"]["importeCliente"]} {operacion["detalles"]["monedaCliente"]}",
            "QUIEN_VA": operacion["detalles"].get("QUIEN VA", "-"),
            "TURNO": operacion["detalles"].get("HORARIO", "-"),
            "OBSERVACIONES": operacion["detalles"].get("observaciones", "-"),
            "BODY": str(data_json)
        }

    return cargar_operacion_proveedores_planilla(worksheet_name, data, rango, observacion_grupo, id_prefix)

# ----------------------------------------------------------------
# CONECTAR CON PEDIDO PROVEEDORES CABLES
#-----------------------------------------------------------------
def conectar_sheet_pedido_proveedores_cables():
    # Conectar con la hoja de cálculo de Google Sheets
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_PROVEEDORES_CABLES, scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)
    sheet_pedido_proveedores = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES)
    return sheet_pedido_proveedores

sheet_pedido_proveedores_cables = conectar_sheet_pedido_proveedores_cables()


# ----------------------------------------------------------------
# CONECTAR CON PEDIDO PROVEEDORES EFECTIVO
#-----------------------------------------------------------------
def conectar_sheet_pedido_proveedores_efectivo():
    # Conectar con la hoja de cálculo de Google Sheets
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_PROVEEDORES_EFECTIVO, scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)
    sheet_pedido_proveedores = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES)
    return sheet_pedido_proveedores

sheet_pedido_proveedores_efectivo = conectar_sheet_pedido_proveedores_efectivo()
