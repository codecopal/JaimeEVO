from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium import webdriver
import time 
from google.oauth2.service_account import Credentials
import gspread
import os

# Herramientas con rutas de planillas
from tools_planillas.tools_cripto import sheet_cripto_review

#FUNCIONES 

#Para cargar las operaciones

def str_to_float(spanish_str):
    clean_str = spanish_str.replace('.', '').replace(',', '.')
    return str(float(clean_str))

def cargar_compra(codigo_cliente,moneda,importe,cotizacion):
    driver.get(urlArbitrajes)
    time.sleep(4)
    
    #Carga de cliente con manejo de error
    try:
        for i in range(3): #le da hasta 10 segundos mas para que cargue bien la pagina
            try:
                # Seleccionar cliente
                clienteInput = driver.find_element(By.XPATH, '/html/body/div/div/div/form/div[3]/div/span/input[2]')
                clienteInput.send_keys(codigo_cliente)
                clienteInput.send_keys(Keys.TAB)
                break  # Salimos del for
            except Exception as e:
                print(f"Error al buscar input: {e}. Reintentando en 5 segundos...")
                time.sleep(5)  # Esperamos antes de reintentar
    except: #intenta loguearse nuevamente y cargar la op
        driver.get(urlLogin)
        time.sleep(2)
        user_box = driver.find_element(By.ID,'userDoc')

        user_box.send_keys('8400')

        pass_box  = driver.find_element(By.ID, 'userPsw')
        pass_box.send_keys('8765')

        iniciar_button = driver.find_element(By.ID, 'loginBtn')
        iniciar_button.click()

        time.sleep(3)
        #vuelve al formulario y busca el campo de cliente
        driver.get(urlArbitrajes)
        for i in range(3): #le da hasta 10 segundos mas para que cargue bien la pagina
            try:
                # Seleccionar cliente
                clienteInput = driver.find_element(By.XPATH, '/html/body/div/div/div/form/div[3]/div/span/input[2]')
                clienteInput.send_keys(codigo_cliente)
                clienteInput.send_keys(Keys.TAB)
                break  # Salimos del for
            except Exception as e:
                print(f"Error al buscar input: {e}. Reintentando en 5 segundos...")
                time.sleep(5)  # Esperamos antes de reintentar


    #seleccionar la moneda
    monedaInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[5]/div/select")
    monedaInput.send_keys(moneda)

    #POR DEFAULT ESTA PUESTO A DOLARES
    
    #Cantidad
    cantidadInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[7]/div/input")
    cantidadInput.send_keys(importe)

    
    #Precio
    precioInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[8]/div/input")
    precioInput.send_keys(cotizacion)
    precioInput.send_keys(Keys.TAB)
    
    time.sleep(2)

    #sAceptar operacion
    botonAceptar = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[11]/div/button[1]")
    botonAceptar.click()
    
    time.sleep(2)
    
    botonConfirmar = driver.find_element(By.XPATH,"/html/body/div[2]/div/div[10]/button[1]")
    botonConfirmar.click()

    #botonOk = driver.find_element(By.XPATH,"/html/body/div[2]/div/div[10]/button[1]")
    #botonOk.click()

    time.sleep(2)
    
def cargar_venta(codigo_cliente,moneda,importe,cotizacion):
    driver.get(urlArbitrajes)
    time.sleep(4)
    
    #default esta puesto compra
    ventaSlot = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[2]/div/div[2]/label/input")
    ventaSlot.click()

    #seleccionar cliente
    clienteInput = driver.find_element(By.XPATH, '/html/body/div/div/div/form/div[3]/div/span/input[2]')
    clienteInput.send_keys(codigo_cliente)
    clienteInput.send_keys(Keys.TAB)

    #seleccionar la moneda
    monedaInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[5]/div/select")
    monedaInput.send_keys(moneda)

    #POR DEFAULT ESTA PUESTO A DOLARES
    
    #Cantidad
    cantidadInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[7]/div/input")
    cantidadInput.send_keys(importe)

    #Precio
    precioInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[8]/div/input")
    precioInput.send_keys(cotizacion)
    precioInput.send_keys(Keys.TAB)
    
    time.sleep(2)

    #Aceptar operacion
    botonAceptar = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[11]/div/button[1]")
    botonAceptar.click()
    
    time.sleep(2)

    botonConfirmar = driver.find_element(By.XPATH,"/html/body/div[2]/div/div[10]/button[1]")
    botonConfirmar.click()
    
    #botonOk = driver.find_element(By.XPATH,"/html/body/div[2]/div/div[10]/button[1]")
    #botonOk.click()

    time.sleep(2)
    #input("Press Enter to continue...")

def cargar_pase(codigo_cliente_envia,codigo_cliente_recibe,moneda,importe):
    driver.get(urlCauciones)
    time.sleep(4)
    
    #default esta puesto compra
    
    #seleccionar cliente
    clienteInput = driver.find_element(By.XPATH, '/html/body/div/div/div/form/div[3]/div/span/input[2]')
    clienteInput.send_keys(codigo_cliente_envia)
    clienteInput.send_keys(Keys.TAB)

    #seleccionar la moneda
    monedaInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[5]/div/select")
    monedaInput.send_keys(moneda)

    #POR DEFAULT ESTA PUESTO A DOLARES
    
    #Cantidad
    cantidadInput = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[6]/div/input")
    cantidadInput.send_keys(importe)

    #Observacion 1
    observacion1Input = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[7]/div/textarea")
    observacion1Input.send_keys(codigo_cliente_recibe)

    #CLIENTE 2
    clienteInput = driver.find_element(By.XPATH, '/html/body/div/div/div/form/div[8]/div/span/input[2]')
    clienteInput.send_keys(codigo_cliente_recibe)
    clienteInput.send_keys(Keys.TAB)

    #Observacion 2
    observacion1Input = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[9]/div/textarea")
    observacion1Input.send_keys(codigo_cliente_envia)
    
    time.sleep(2)

    botonAceptar = driver.find_element(By.XPATH,"/html/body/div/div/div/form/div[10]/div/button[1]")
    botonAceptar.click()

    botonConfirmar = driver.find_element(By.XPATH,"/html/body/div[2]/div/div[10]/button[1]")
    botonConfirmar.click()

    #botonOk = driver.find_element(By.XPATH,"/html/body/div[2]/div/div[10]/button[1]")
    #botonOk.click()

    time.sleep(2)
    

#VARIABLES  
driver = webdriver.Edge()  # Optional argument, if not specified will search path.

urlLogin = "http://10.105.20.10/websystem/cripto/arbitrajes.php"
urlArbitrajes = "http://10.105.20.10/websystem/cripto/arbitrajes.php"
urlCauciones = "http://10.105.20.10/websystem/cripto/cauciones.php"


wallets = {
    "OWNBIT":4553,
    "OWNBIT #2":4553,
    "TRUST WALLET":	5899,
    "BINANCE COPAL":5040,
    "FUSIBLE":5465,
    "OFAC": 5659,
    "KUCOIN COPAL":5132,
    "BITGET":6132,
    "BITGET COPAL":6132
}

#ALGORITMOS
# OBTENER INFORMACIONAdem DE CRIPTO
page_registros = sheet_cripto_review.worksheet("REGISTROS")

driver.get('http://10.105.20.10/websystem/cripto/login.php')

time.sleep(2) # Let the user actually see something!

user_box = driver.find_element(By.ID,'userDoc')

user_box.send_keys('8400')

pass_box  = driver.find_element(By.ID, 'userPsw')
pass_box.send_keys('8765')

iniciar_button = driver.find_element(By.ID, 'loginBtn')
iniciar_button.click()

while True:
        
    for i in range(5):
        try:
            # Simulamos la conexión con Google Sheets
            db_registros = page_registros.get_values("A8:R100")
            break  # Salimos del for
        except gspread.exceptions.APIError as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
    
    for x in db_registros:

        cargar_imprimir = x[0]
        nop_imprimir = x[1]
        status_imprimir = x[14]

        print(f"{cargar_imprimir} + {status_imprimir}")

        if cargar_imprimir == "1" and status_imprimir not in ["CARGADO","FALLA CARGA COMPRA","FALLA CARGA VENTA","FALLA CARGA CAUCION"]:
            print(f'{nop_imprimir} cargandose')
            
            CODIGO_CLIENTE_REGISTRO = x[2]
            OPERACION = x[6]
            if OPERACION == "Venta":
                CODIGO_CLIENTE_COMPRA =wallets[x[13]]  # compra = entrada
                CODIGO_CLIENTE_VENTA = x[2] #venta = salida
                IMPORTE = str_to_float(x[12])
                COTIZACION_COMPRA = x[17]  
                COTIZACION_VENTA =  1                                           
            else:
                CODIGO_CLIENTE_COMPRA = x[2]
                CODIGO_CLIENTE_VENTA = wallets[x[10]]
                IMPORTE = str_to_float(x[9])
                COTIZACION_COMPRA = 1
                COTIZACION_VENTA = x[17]
            
            #IMPORTE = IMPORTE.split(",")[0]
            #INFO PARA CAUCIONES
            CLIENTE_QUE_ENVIA = CODIGO_CLIENTE_COMPRA
            CLIENTE_QUE_RECIBE = CODIGO_CLIENTE_VENTA 

            # en las cauciones tengo que hacer la entrada y la salida por la 
            IMPORTE_CAUCION = IMPORTE
            
            print(f"La operacion se cargaria con los siguientes datos:\n * CODIGO CLIENTE REGISTRO = {CODIGO_CLIENTE_REGISTRO} \n * OPERACION = {OPERACION} \n * CODIGO_CLIENTE_COMPRA = {CODIGO_CLIENTE_COMPRA} \n * CODIGO CLIENTE VENTA = {CODIGO_CLIENTE_VENTA} \n * IMPORTE = {IMPORTE} \n * COTIZACION COMPRA = {COTIZACION_COMPRA} \n * COTIZACION VENTA = {COTIZACION_VENTA} \n * CLIENTE QUE ENVIA = {CLIENTE_QUE_ENVIA} \n * CLIENTE QUE RECIBE = {CLIENTE_QUE_RECIBE} \n * IMPORTE CAUCION = {IMPORTE_CAUCION}")
            
            time.sleep(1)
            
            compra = False
            venta = False
            caucion = False
            
            page_registros.update("O" + str(int(nop_imprimir) + 7),[["CARGANDO COMPRA"]])
            cargar_compra(CODIGO_CLIENTE_COMPRA,"USDT",IMPORTE,COTIZACION_VENTA)
            compra = True
            time.sleep(1)
            
            page_registros.update("O" + str(int(nop_imprimir) + 7),[["CARGANDO VENTA"]])
            cargar_venta(CODIGO_CLIENTE_VENTA,"USDT",IMPORTE,COTIZACION_COMPRA)
            venta = True
            time.sleep(1)
            
            page_registros.update("O" + str(int(nop_imprimir) + 7),[["CARGANDO CAUCION"]])
            cargar_pase(CLIENTE_QUE_ENVIA,CLIENTE_QUE_RECIBE,"USDT",IMPORTE_CAUCION)
            caucion = True
            time.sleep(1)
            
            if compra and venta and caucion : 
                page_registros.update("O" + str(int(nop_imprimir) + 7),[["CARGADO"]])
                page_registros.update("A" + str(int(nop_imprimir) + 7),[[0]])
    time.sleep(5)
    