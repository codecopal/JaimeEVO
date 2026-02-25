from google.oauth2.service_account import Credentials
import gspread
import asyncio

from tools.tools_tiempo import get_actual_date,get_actual_time
from staging_routes.planillas_routes import SCOPES,SERVICE_ACCOUNT_JAIME_TESO_LOGIS,SAMPLE_SPREADSHEET_ID_TESO
from tools.tools_resumenes import generar_resumen_operacion_turno,generar_resumen_operacion_logistica
################################ CAMBIO TOOLS ####################################

def conectar_sheet_teso():
    #Connect with GS Spreadsheet
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_TESO_LOGIS,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    sheet_cambio = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_TESO)
    
    return sheet_cambio

sheet_teso = conectar_sheet_teso()


def cargar_pase_sistemas (lista,sheet_tesoreria=sheet_teso):
    try:
        sheet_tesoreriaa = sheet_tesoreria.worksheet("DEL RIO")

        numero_registro_efectivo = sheet_tesoreriaa.get_values("E1")
        rango_inicio = 159 + int(numero_registro_efectivo[0][0])
        # rango_inicio = str(rango_inicio)

        rango_fin = 283

        for index, row_values in enumerate(lista):
            if rango_inicio + index <= rango_fin:
                # Actualizar celdas F, G, H en cada fila según los valores de la lista
                sheet_tesoreriaa.update(f"F{rango_inicio + index}", [[row_values[0]]])
                sheet_tesoreriaa.update(f"G{rango_inicio + index}", [[row_values[1]]])
                sheet_tesoreriaa.update(f"H{rango_inicio + index}", [[row_values[2]]])
            else:
                break
    except:
        print("Error en la carga de la lista:" + lista)


def cargar_montos_logistica_teso_planilla(operador,cliente,operacion,data_json,sheet_tesoreria=sheet_teso):

    logistica_worksheet = sheet_tesoreria.worksheet("Logistica Aut")
    
    CUENTA_CLIENTE = cliente
    CODIGO_CLIENTE = cliente.split("-")[0]
    NOMBRE_CLIENTE = cliente.split("-")[1]

    numero_registro_efectivo = logistica_worksheet.get_values("V1")
    rango_inicio = 2 + int(numero_registro_efectivo[0][0])
    rango_inicio = str(rango_inicio) 
    
    rango_fin = 500
    monedas_pesos = ["ARS","PESOS","AR","$","PE"]
    monedas_dolar = ["US","USD","DOLARES","DOLAR",'BILLE','BILLES','BILLETES','BB','US','DOLARES','DÓLARES']
    monedas_eu = ['EURO','EURO ARG','EURO EU', 'EU','EUROS','EUROS ARG','EUROS EU']
    monedas_real = ["REAL","REALES"]
    monedas_libra = ["LIBRAS","LIBRA"]
    

    logistica_worksheet.update(f"w{rango_inicio}", [[CODIGO_CLIENTE]])
    logistica_worksheet.update(f"c{rango_inicio}", [[generar_resumen_operacion_logistica(operador,CUENTA_CLIENTE,operacion)]])
    logistica_worksheet.update(f"e{rango_inicio}", [[NOMBRE_CLIENTE]])

    for importe in operacion["detalles"]["importes"]:
        
        if importe["tipoOperacion"] == "BUSCAMOS" and importe["moneda"] in monedas_pesos:
            logistica_worksheet.update(f"x{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS ARS")
        elif importe["tipoOperacion"] == "BUSCAMOS" and importe["moneda"] in monedas_dolar:
            logistica_worksheet.update(f"aa{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS USD")
        elif importe["tipoOperacion"] == "BUSCAMOS" and importe["moneda"] in monedas_eu:
            logistica_worksheet.update(f"af{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS EU")
        elif importe["tipoOperacion"] == "BUSCAMOS" and importe["moneda"] in monedas_real:
            logistica_worksheet.update(f"ah{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS REAL")
        elif importe["tipoOperacion"] == "BUSCAMOS" and importe["moneda"] in monedas_libra:
            logistica_worksheet.update(f"ak{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS LIBRA")


        if importe["tipoOperacion"] == "PAGAMOS" and importe["moneda"] in monedas_pesos:
            logistica_worksheet.update(f"x{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS ARS")

        elif importe["tipoOperacion"] == "PAGAMOS" and importe["moneda"] in monedas_dolar:
            logistica_worksheet.update(f"aa{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS USD")

        elif importe["tipoOperacion"] == "PAGAMOS" and importe["moneda"] in monedas_eu:
            logistica_worksheet.update(f"af{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS EU")

        elif importe["tipoOperacion"] == "PAGAMOS" and importe["moneda"] in monedas_real:
            logistica_worksheet.update(f"ah{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS REAL")

        elif importe["tipoOperacion"] == "PAGAMOS" and importe["moneda"] in monedas_libra:
            logistica_worksheet.update(f"ak{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS LIBRA")



def cargar_montos_turnos_planilla(operador,cliente,operacion,sheet_tesoreria=sheet_teso):

    ts_worksheet = sheet_tesoreria.worksheet("Turnos Aut")
    
    CUENTA_CLIENTE = cliente
    CODIGO_CLIENTE = cliente.split("-")[0]
    NOMBRE_CLIENTE = cliente.split("-")[1]

    numero_registro_efectivo = ts_worksheet.get_values("V1")
    rango_inicio = 2 + int(numero_registro_efectivo[0][0])
    rango_inicio = str(rango_inicio) 
    
    rango_fin = 500
    monedas_pesos = ["ARS","PESOS","AR","$","PE"]
    monedas_dolar = ["US","USD","DOLARES","DOLAR",'BILLE','BILLES','BILLETES','BB','US','DOLARES','DÓLARES']
    monedas_eu = ['EURO','EURO ARG','EURO EU', 'EU','EUROS','EUROS ARG','EUROS EU']
    monedas_real = ["REAL","REALES"]
    monedas_libra = ["LIBRAS","LIBRA"]
    

    ts_worksheet.update(f"w{rango_inicio}", [[CODIGO_CLIENTE]])
    ts_worksheet.update(f"b{rango_inicio}", [[operacion]])
    ts_worksheet.update(f"c{rango_inicio}", [[generar_resumen_operacion_turno(operador,CUENTA_CLIENTE,operacion)]])
    ts_worksheet.update(f"e{rango_inicio}", [[NOMBRE_CLIENTE]])

    for importe in operacion["importes"]:
        
        if importe["tipoOperacion"] == "TRAE" and importe["moneda"] in monedas_pesos:
            ts_worksheet.update(f"x{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS ARS")
        elif importe["tipoOperacion"] == "TRAE" and importe["moneda"] in monedas_dolar:
            ts_worksheet.update(f"aa{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS USD")
        elif importe["tipoOperacion"] == "TRAE" and importe["moneda"] in monedas_eu:
            ts_worksheet.update(f"af{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS EU")
        elif importe["tipoOperacion"] == "TRAE" and importe["moneda"] in monedas_real:
            ts_worksheet.update(f"ah{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS REAL")
        elif importe["tipoOperacion"] == "TRAE" and importe["moneda"] in monedas_libra:
            ts_worksheet.update(f"ak{rango_inicio}", [[importe["importe"]]])
            # print("BUSCAMOS LIBRA")


        if importe["tipoOperacion"] == "RETIRA" and importe["moneda"] in monedas_pesos:
            ts_worksheet.update(f"x{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS ARS")

        elif importe["tipoOperacion"] == "RETIRA" and importe["moneda"] in monedas_dolar:
            ts_worksheet.update(f"aa{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS USD")

        elif importe["tipoOperacion"] == "RETIRA" and importe["moneda"] in monedas_eu:
            ts_worksheet.update(f"af{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS EU")

        elif importe["tipoOperacion"] == "RETIRA" and importe["moneda"] in monedas_real:
            ts_worksheet.update(f"ah{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS REAL")

        elif importe["tipoOperacion"] == "RETIRA" and importe["moneda"] in monedas_libra:
            ts_worksheet.update(f"ak{rango_inicio}", [[f"-{importe["importe"]}"]])
            # print("PAGAMOS LIBRA")

