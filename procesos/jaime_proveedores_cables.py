# Herramientas de conexion a planillas
from tools_planillas.tools_proveedores import sheet_pedido_proveedores_cables
import gspread

# Herramientas para procesar afip
from tools.tools_datos import convertir_string_a_dicc
from tools.tools_resumenes import generar_resumen

# Herramientas con rutas de planillas
from staging_routes.planillas_routes import SAMPLE_SPREADSHEET_ID_TTARS
from staging_routes.tgrm_routes import bot,bot2,tt_internacional_group_id,pagos_entre_clientes_usd,pagos_entre_clientes_ars

# Herramientas de librerias generales
import time

print("Iniciado chequeo planilla proveedores.")
print("------------------------------")
n = 0

while True:
    n+= 1
    contador_rPP = 4
    contador_ePP = 4
    contador_pDE = 4
    contador_cEC = 4
    contador_chin = 4
       
    print("Ciclo " + str(n) + " de RECIBO x PROVEEDOR corriendo:\n")                                    
    #::::::::::::::::::::::::::::::::::::::::::::::Recibo PP PLANILLA::::::::::::::::::::::::::::::::::::::::::::
    for i in range(5):
        try:
            # Simulamos la conexión con Google Sheets
            valores_de_la_hoja_reciboPP = sheet_pedido_proveedores_cables.worksheet("RECIBO X PROVEEDOR")
            gsRpp = valores_de_la_hoja_reciboPP.get_values("A4:$U")
            break  # Salimos del for
        except gspread.exceptions.APIError as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
        except Exception as e:
            print("sucedio otro error")
            time.sleep(60)
    
    for x in gsRpp:
        if x[13] and x[18]:
            
            body = x[-3] # x es String 
            protocolo = x[-2] #>>>> con estos datos se va a relizar el condicional de protocolo y tipo de operacion
            status = x[-1]
            mensaje = "ESPERANDO ACCION"
            operador =x[0] 
            importe = x[4]
            proveedor = x[5]
            cuenta_cliente = x[2]
            body = convertir_string_a_dicc(body)
                        
            if protocolo == '103':
                valores_de_la_hoja_reciboPP.update(f'R{contador_rPP}', [[0]])
                valores_de_la_hoja_reciboPP.update(f'U{contador_rPP}', [["CANCELADO"]])
                mensaje = "CANCELADO"

            elif protocolo == '204':
                valores_de_la_hoja_reciboPP.update(f'R{contador_rPP}', [[0]])
                valores_de_la_hoja_reciboPP.update(f'U{contador_rPP}', [["NOTIFICADO: ENVIADO AL GRUPO"]])
          
                mensaje = "NOTIFICADO: ENVIADO AL GRUPO"
 
            elif protocolo == '306' :
                comentario_validador = x[-7] #Modificacion
                msg= generar_resumen(operador,cuenta_cliente,body) + f"- COMENTARIO VALIDADOR = {comentario_validador}"
                msg+= "\n"
                msg+= f'Identificador: {x[13]}'
                bot.send_message(tt_internacional_group_id,msg)   
                valores_de_la_hoja_reciboPP.update(f'R{contador_rPP}', [[0]])
                valores_de_la_hoja_reciboPP.update(f'U{contador_rPP}', [["NOTIFICADO: LIQUIDADO"]])
                mensaje = "NOTIFICADO: LIQUIDADO"
   

            if x[13] != "": print(f"{x[13]}:{status} - {importe}")
        contador_rPP += 1                  
        
    print("------------------------------\n")
    #__________________________________________Fin recibo PP__________________________________________________________________________________
    
    print("Ciclo " + str(n) + " de ENVIO x PROVEEDOR corriendo:\n")
    #::::::::::::::::::::::::::::::::::::::::::::::Envio PP PLANILLA::::::::::::::::::::::::::::::::::::::::::::
    for i in range(5):
        try:
            # Simulamos la conexión con Google Sheets
            valores_de_la_hoja_envio_x_proveedor = sheet_pedido_proveedores_cables.worksheet("ENVIO X PROVEEDOR")
            gsEpp = valores_de_la_hoja_envio_x_proveedor.get_values("A4:$V")
            break  # Salimos del for
        except gspread.exceptions.APIError as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
    
    for x in gsEpp:
        if x[14] and x[19]:
            body = x[-3] # x es String 
            protocolo = x[-2] #>>>> con estos datos se va a relizar el condicional de protocolo y tipo de operacion
            status = x[-1]
            importe = x[4]
            mensaje = "ESPERANDO ACCION"
            operador =x[1] 
            proveedor = x[5]
            cuenta_cliente = x[2]
            body = convertir_string_a_dicc(body)


            if protocolo == '103':
                for i in range(5):
                    try:
                        # Simulamos la conexión con Google Sheets
                        valores_de_la_hoja_envio_x_proveedor = sheet_pedido_proveedores_cables.worksheet("ENVIO X PROVEEDOR")
                        gsEpp = valores_de_la_hoja_envio_x_proveedor.get_values("C4:$V")
                        break  # Salimos del for
                    except gspread.exceptions.APIError as e:
                        print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
                        time.sleep(60)  # Esperamos antes de reintentar

                valores_de_la_hoja_envio_x_proveedor.update(f'v{contador_ePP}', [["CANCELADO"]])
                valores_de_la_hoja_envio_x_proveedor.update(f's{contador_ePP}', [[0]])

                mensaje = "CANCELADO"
               
            elif protocolo == '204':
                valores_de_la_hoja_envio_x_proveedor.update(f'V{contador_ePP}', [["NOTIFICADO: ENVIADO AL GRUPO"]])
                valores_de_la_hoja_envio_x_proveedor.update(f'S{contador_ePP}', [[0]])
                mensaje = "NOTIFICADO: ENVIADO AL GRUPO"

            
            elif protocolo == '306':
                comentario_validador = x[-7]
                msg= generar_resumen(operador,cuenta_cliente,body) + f"- COMENTARIO VALIDADOR = {comentario_validador}"
                msg+= "\n"
                msg+= f'Identificador: {x[14]}'
                bot.send_message(tt_internacional_group_id,msg)
                valores_de_la_hoja_envio_x_proveedor.update(f'V{contador_ePP}', [["NOTIFICADO: LIQUIDADO"]])                        
                valores_de_la_hoja_envio_x_proveedor.update(f'S{contador_ePP}', [[0]])
                mensaje = "NOTIFICADO: LIQUIDADO"
                
            
            
            if x[12] != "": print(f"{x[12]}:{status} - {importe}")
        contador_ePP += 1
    print("------------------------------\n")
    

    time.sleep(50)


"""
    ESPERANDO ACCION
    CANCELADO 103
    NOTIFICADO: ENVIADO AL GRUPO 204
    NOTIFICADO: LIQUIDADO 306
"""