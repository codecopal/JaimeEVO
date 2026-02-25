# Herramientas oara obtener rutas de prueba
from staging_routes.operaciones_op import *
from staging_routes.tgrm_routes import *
from staging_routes.vars import *

#Herramientas de conexion a planillas
from tools_planillas.tools_logistica import obtener_logistica_db,modificar_spreadsheet_logistica

# Herramientas para procesar informacion de strings
from tools.tools_tgrm import define_inline_markup
from tools.tools_tiempo import get_actual_time
from tools.tools_datos import convertir_string_a_dicc
import time

#:::::::::::::::::::::::::BOT::::::::::::::::::::::::::::::::::::::::::::

print("Iniciado chequeo logisticas.")
print("------------------------------")
n = 0
while True:
    n+= 1
    print("Ciclo " + str(n) + " de logistica corriendo:\n")
    #::::::::::::::::::::::: IMPRIMO LA HOJA::::::::::::::::::::::::::::::::

    #::::::::::::::::::::::::::: DICCIONARIOS::::::::::::::::::::::::::::::::
    mensaje_logistica= {}
    #:::::::::::::::::::: VARIABLES::::::::::::::::::::::::::::::::::::::::::
    numero_registro = 5
    contador = 1
    
    for row in obtener_logistica_db():
        
        if row[0] != "":
            
            nop = row[0]
            protocolo = row[-1]
            try:
                datos = convertir_string_a_dicc(row[-2])
            except:
                next

            status_jaime = row[-3]
            status = row[22]
            operador = row[2]
            cliente = row[3]
            
            if protocolo == "101" and  status != "": #Este tiene que ser el mismo valor que la columan SEND!!!!!  not status != "" status != ""
                modificar_spreadsheet_logistica("Y" + str(numero_registro),[0])
                modificar_spreadsheet_logistica("Z" + str(numero_registro),[f"NOTIFICADO: {status}"])
            else: 
                 print(f'Status de la logistica:{str(nop)}<->{operador} <-> {cliente}<-> {status}')
        
        numero_registro +=1 
    print("\n\n")
    time.sleep(30)
