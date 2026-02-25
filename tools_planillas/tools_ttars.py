# Variables de rutas para subir todo 
from staging_routes.planillas_routes import SCOPES,SERVICE_ACCOUNT_JAIME_TT_ARS,SAMPLE_SPREADSHEET_ID_TTARS

#Herramientas para la conexion con planillas de google
from google.oauth2.service_account import Credentials
import gspread

import ast
from tools.tools_datos import sacar_numeros_aprobacion

def conectar_sheet_tt_ars():
    #Connect with GS Spreadsheet
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_TT_ARS,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    sheet_tt_ars = agc_db.open_by_key(SAMPLE_SPREADSHEET_ID_TTARS)
    
    return sheet_tt_ars

sheet_tt_ars = conectar_sheet_tt_ars()

def cargar_operacion_planilla_tt_ars(rows,prompt,sheet_tt_ars=sheet_tt_ars):
    
    page_ars_tt = sheet_tt_ars.worksheet("REGISTRO 2")
    registro_operaciones_raw = page_ars_tt.get_values("c1")
    
    registro_operaciones = str(int(registro_operaciones_raw[0][0]) + 5)

    #RAZON SOCIAL	CUIT	BANCO	CBU	NUMERO DE CTA	OBSERVACIONES	IMPORTE
    for row in rows:
        page_ars_tt.update("D" + registro_operaciones + ":I"  + registro_operaciones,[row[:6]])
        page_ars_tt.update("K" + registro_operaciones + ":R"  + registro_operaciones,[row[7:]])
        #page_ars_tt.update("X" + registro_operaciones,[str(datos)])
        page_ars_tt.update("T" + registro_operaciones,[[row[6]]])
        page_ars_tt.update("B" + registro_operaciones,[[prompt]])
        numero_registro = int(registro_operaciones)
        print(numero_registro)
        numero_registro +=1
        print(numero_registro)
        registro_operaciones = str(numero_registro)


def ordenar_datos_tt_ars(texto, observaciones, cliente, operador, importe_default,comision):
    """
    Procesa los datos de comanda e instrucción, devolviendo una sola lista estructurada.
    El formato de la lista será:
    [cuit, banco, cbu, "-", observaciones, importe, "-", "-", "-", "-", "-", cliente, "-", operador]
    
    Args:
        texto (str): Texto con formato de lista de diccionarios.
        observaciones (str): Observaciones que se agregarán a cada registro.
        cliente (str): Cliente que se asociará a cada registro.
        operador (str): Operador que se asociará a cada registro.
        importe_default (str): Importe por defecto a usar si no está definido en el diccionario.
    
    Returns:
        list: Una lista de listas con el formato estructurado.
    """
    try:
        # Convertir el texto a un objeto de Python
        datos = ast.literal_eval(texto.replace("```","").replace("python","").replace("None",'"-"'))
        
        # Procesar cada registro para acomodarlo al formato requerido
        lista_estructurada = []
        for registro in datos:
            titular = str(registro.get("titular", ""))
            cuit = str(registro.get("cuit", ""))
            cbu = str(registro.get("cbu", ""))
            banco = detectar_banco(cbu.strip())  # Tomar los primeros 3 dígitos del CBU como banco
            
            if str(registro.get("importe", importe_default)) == "None": 
                importe =  importe_default# Usar el importe por defecto si no está definido
            else:
                importe = str(registro.get("importe", importe_default))
            tipo = "COBRAMOS" if "COBRAMOS" in comision.upper() else "PAGAMOS" if "PAGAMOS" in comision.upper() else "-"

            try:
                numero_comision = str(sacar_numeros_aprobacion(comision.replace("k","000"))[0])
            except: 
                numero_comision = "-"
            
            # Crear la estructura para este registro
            registro_estructurado = [
                titular.strip(), cuit.strip(), banco, cbu.strip(), "-", observaciones.strip(), importe.strip(), 
                tipo, numero_comision, "-", "-", "-", cliente.strip(), "-", operador.strip()
            ]   
            
            # Agregar a la lista final
            lista_estructurada.append(registro_estructurado)
        
        return lista_estructurada
    
    except Exception as e:
        print(f"Error procesando el texto: {e}")
        return None

def detectar_banco(cbu_cvu):
    """
    Detecta el banco o billetera digital a partir de los primeros 4 o 8 digitos de un CBU o CVU.

    Args:
        cbu_cvu (str): CBU o CVU como cadena de texto.

    Returns:
        str: Nombre del banco si se encuentra el codigo; de lo contrario, un mensaje indicando que no se detecto.
    """
    # Diccionario con codigos de bancos y billeteras digitales
    bancos = {
        "0070": "Banco Galicia",
        "0720": "Banco Santander",
        "0170": "Banco BBVA",
        "0140": "Banco Provincia",
        "0290": "Banco Ciudad",
        "0340": "Banco Patagonia",
        "0110": "Banco Nacion",
        "000000": "Mercado Pago",
        "0150": "Banco ICBC",
        "1500": "Banco HSBC",
        "2850": "Banco Macro",
        "2590": "Banco Itau-Macro",
        "0270": "Banco Supervielle",
        "0200": "Banco de Cordoba",
        "0000": "Lemon",
        "1430": "Brubank",
        "1910": "Banco Credicoop",
        "2990": "Banco Comafi",
        "0440": "Banco Hipotecario",
        "4530": "Naranja X",
        "3220": "Banco Industrial (BIND)",
    }
    
    # Validacion de entrada
    if not cbu_cvu or len(cbu_cvu) < 4:
        return "CBU/CVU invalido. Debe tener al menos 4 digitos."
    
    # Extraer los primeros 4 y 8 digitos
    codigo_cbu = cbu_cvu[:4]
    codigo_cvu = cbu_cvu[:8]

    # Buscar el banco
    if codigo_cvu in bancos:
        return bancos[codigo_cvu]
    elif codigo_cbu in bancos:
        return bancos[codigo_cbu]
    else:
        return "-"
    
